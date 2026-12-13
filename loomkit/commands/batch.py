"""./loom batch: apply a sequence of write operations (add, write, set, resolve) from stdin in one atomic ledger transaction."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

from ..ledger.base import die
from ..ledger.branch import replaying
from ..ledger.own_branch import merge_rule
from ..ledger.pipeline import Pipeline, parse_kv
from ..ledger.registry import Registry
from ..ledger.work import resolve_target, restore_work, separate, snapshot_work
from .edit import _add, _resolve, _set, _write

SUPPORTED_OPS = ("add", "write", "set", "resolve")


def _to_pairs(item: dict, idx: int, *, required: bool) -> list[str]:
    pairs: list[str] = []
    if "fields" in item:
        fields = item["fields"]
        if not isinstance(fields, dict):
            die(f"batch op #{idx}: 'fields' must be a JSON object")
        for k, v in fields.items():
            if not isinstance(k, str) or not k.strip():
                die(f"batch op #{idx}: field keys must be non-empty strings")
            if isinstance(v, list):
                pairs.append(f"{k}={','.join(str(x) for x in v)}")
            else:
                pairs.append(f"{k}={'' if v is None else v}")
    if "pairs" in item:
        raw_pairs = item["pairs"]
        if not isinstance(raw_pairs, list) or not all(isinstance(x, str) for x in raw_pairs):
            die(f"batch op #{idx}: 'pairs' must be a list of 'k=v' strings")
        pairs.extend(raw_pairs)
    if required and not pairs:
        die(f"batch op #{idx}: requires non-empty 'fields' or 'pairs'")
    return pairs


def _parse_ops(raw: str) -> list[dict]:
    stripped = raw.strip()
    if not stripped:
        die("batch expects a JSON array or NDJSON objects on stdin (got empty input)")
    if stripped.startswith("["):
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError as exc:
            die(f"batch: invalid JSON array: {exc.msg}")
        if not isinstance(data, list) or not data:
            die("batch: JSON array must be non-empty")
        items = data
    else:
        items = []
        for lineno, line in enumerate(stripped.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as exc:
                die(f"batch line {lineno}: invalid JSON: {exc.msg}")
        if not items:
            die("batch expects at least one JSON operation on stdin")
    return [_validate_op(item, idx) for idx, item in enumerate(items, 1)]


def _validate_op(item, idx: int) -> dict:
    if not isinstance(item, dict):
        die(f"batch op #{idx}: each operation must be a JSON object")
    op = item.get("op")
    if op not in SUPPORTED_OPS:
        die(f"batch op #{idx}: unsupported op {op!r}; supported: {', '.join(SUPPORTED_OPS)}")
    if op == "add":
        id_, entry = item.get("id"), item.get("entry")
        if not isinstance(id_, str) or not id_.strip() or not isinstance(entry, str) or not entry.strip():
            die(f"batch op #{idx} (add): requires non-empty string 'id' and 'entry'")
        return {"op": "add", "id": id_.strip(), "entry": entry.strip(), "pairs": _to_pairs(item, idx, required=False)}
    if op == "write":
        id_, section, text = item.get("id"), item.get("section"), item.get("text")
        if not isinstance(id_, str) or not id_.strip() or not isinstance(section, str) or not section.strip():
            die(f"batch op #{idx} (write): requires non-empty string 'id' and 'section'")
        if not isinstance(text, str):
            die(f"batch op #{idx} (write): requires string 'text'")
        return {"op": "write", "id": id_.strip(), "section": section.strip(), "text": text}
    if op == "set":
        id_ = item.get("id")
        if not isinstance(id_, str) or not id_.strip():
            die(f"batch op #{idx} (set): requires non-empty string 'id'")
        return {"op": "set", "id": id_.strip(), "pairs": _to_pairs(item, idx, required=True)}
    ref = item.get("ref")
    route = item.get("route", "")
    if not isinstance(ref, str) or "#" not in ref or not ref.partition("#")[2]:
        die(f"batch op #{idx} (resolve): requires 'ref' in '<ID>#<entry>' format")
    if route is None:
        route = ""
    if not isinstance(route, str):
        die(f"batch op #{idx} (resolve): 'route' must be a string")
    return {"op": "resolve", "ref": ref.strip(), "route": route}


def _op_label(op: dict) -> str:
    if op["op"] == "add":
        return f"add {op['id']} {op['entry']}"
    if op["op"] == "write":
        return f"write {op['id']} {op['section']}"
    if op["op"] == "set":
        return f"set {op['id']}"
    return f"resolve {op['ref']}"


def _snap(path: Path, snapshot: dict[Path, bytes | None]):
    p = path.resolve()
    if p not in snapshot:
        snapshot[p] = p.read_bytes() if p.is_file() else None


def _restore(reg: Registry, snapshot: dict[Path, bytes | None], work_snap: dict[str, str]):
    for p, data in snapshot.items():
        if data is None:
            if p.exists():
                p.unlink()
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    for id_, old_sha in work_snap.items():
        restore_work(reg, id_, old_sha)


def _run_op(reg: Registry, op: dict, snapshot: dict[Path, bytes | None], work_snap: dict[str, str]):
    pl = Pipeline(reg)
    kind = op["op"]
    if kind == "add":
        d = pl.get(op["id"])
        e = reg.entry(d.kind, op["entry"])
        if separate(reg, e):
            if replaying():
                return
            work_snap.setdefault(d.id, snapshot_work(reg, d.id))
        elif not reg.ledger.enabled:
            _snap(d.path, snapshot)
        _add(reg, argparse.Namespace(id=op["id"], entry=op["entry"], pairs=op["pairs"]))
        return
    if kind == "write":
        if not reg.ledger.enabled:
            _snap(pl.get(op["id"]).path, snapshot)
        _write(reg, argparse.Namespace(id=op["id"], section=op["section"]), op["text"])
        return
    if kind == "set":
        d = pl.get(op["id"])
        updates = dict(parse_kv(x) for x in op["pairs"])
        status = updates.get("status")
        if status and status != d.status:
            if status == merge_rule(reg, d).get("at") or status in reg.kinds[d.kind]["terminal"]:
                die(f"batch cannot transition {d.id} to {status!r}; run ./loom set {d.id} status={status} directly")
        if not reg.ledger.enabled:
            _snap(d.path, snapshot)
        _set(reg, argparse.Namespace(id=op["id"], pairs=op["pairs"]))
        return
    doc_id, _, entry_id = op["ref"].partition("#")
    d = pl.get(doc_id)
    target = resolve_target(reg, d, entry_id)
    if target is not d:
        if replaying():
            return
        work_snap.setdefault(d.id, snapshot_work(reg, d.id))
    elif not reg.ledger.enabled:
        _snap(d.path, snapshot)
    _resolve(reg, argparse.Namespace(ref=op["ref"], route=op["route"]))


def cmd_batch(reg: Registry, a):
    raw = sys.stdin.read()
    ops = _parse_ops(raw)
    if reg.ledger.command:
        reg.ledger.command["stdin"] = raw
    snapshot: dict[Path, bytes | None] = {}
    work_snap: dict[str, str] = {}
    out_holder: list[str] = []

    def _run_batch():
        if snapshot or work_snap:
            _restore(reg, snapshot, work_snap)
            snapshot.clear()
            work_snap.clear()
        buf = io.StringIO()
        idx = 0
        current = None
        try:
            with contextlib.redirect_stdout(buf):
                for idx, op in enumerate(ops, 1):
                    current = op
                    _run_op(reg, op, snapshot, work_snap)
        except SystemExit as exc:
            _restore(reg, snapshot, work_snap)
            msg = str(exc.code or "").removeprefix("loom: ").strip()
            label = _op_label(current) if current else "batch"
            die(f"batch op #{idx} ({label}): {msg}" if msg else f"batch op #{idx} ({label}) failed")
        except BaseException:
            _restore(reg, snapshot, work_snap)
            raise
        out_holder[:] = [buf.getvalue()]

    reg.ledger.write(_run_batch, event="batch", what=f"batch {len(ops)} ops", atomic=True, Count=len(ops))
    if out_holder and out_holder[0]:
        sys.stdout.write(out_holder[0])
