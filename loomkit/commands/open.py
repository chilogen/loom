"""./loom open: the human's entry point — a local page with the judgment cards waiting on you at the top; clicking an option posts it (the ledger records "by hand").

The page belongs to Loom and goes through no model. It is a thin client: the server answers with data, the page (static files in loomkit/page/, shipped
in the engine, nothing loaded from the network) draws it. Every data endpoint returns what a command already prints from, so the page and the CLI can't drift:
  GET /judgments = ./loom next human --json · GET /board = the data ./loom board prints · GET /doc/<ID> = ./loom export <ID> · GET /schema = ./loom export --schema
The server holds no state: every request re-reads the ledger, and killing it loses no facts.
The file recording the process ID is in the system temp directory, not the ledger. No authentication: it listens only locally, trust first.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from ..ledger.base import LATEST, LOOM_DIR, VERSION_TAGS, die, git, read_lock
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.judgments import judge, waiting
from .board import board_data
from .export import export_doc, export_schema


PAGE_DIR = Path(__file__).resolve().parent.parent / "page"
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".json": "application/json"}


class NotFound(Exception):
    pass


def data(path: str):
    """The data endpoints: path → a function of the registry returning JSON-able data, or None when the path isn't one of them."""
    def fresh(fn):
        def run(reg):
            reg.ledger.refresh()
            return fn(reg)
        return run
    if path == "/judgments":
        return fresh(lambda reg: waiting(reg, Pipeline(reg)))
    if path == "/board":
        return fresh(board_data)
    if path == "/schema":
        return fresh(export_schema)
    if path.startswith("/doc/"):
        id_ = unquote(path[len("/doc/"):])

        def doc(reg):
            pl = Pipeline(reg)
            if id_ not in pl.docs:
                raise NotFound(f"{id_} not found")
            return export_doc(reg, pl, pl.docs[id_])
        return fresh(doc)
    return None


def static(path: str) -> Path | None:
    """GET / is the page; GET /page/<file> its static files. Only files directly in the page directory are served."""
    name = "index.html" if path in ("/", "/index.html") else path[len("/page/"):] if path.startswith("/page/") else ""
    if not name or "/" in name or "\\" in name or name.startswith("."):
        return None
    f = PAGE_DIR / name
    return f if f.is_file() and f.suffix in TYPES else None


def lock_engine(root: Path) -> list[str]:
    """Resolve the engine selected by the lock, including a moving latest tag."""
    source, version, commit = read_lock(root)
    if version == LATEST:
        upstream = str(root / source) if source.startswith((".", "/")) else source
        tags = git("-C", upstream, "tag", "-l", VERSION_TAGS, "--sort=-v:refname", cwd=root, check=False)
        tag = next(iter(tags.stdout.split()), "")
        commit = git("-C", upstream, "rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}",
                     cwd=root, check=False).stdout.strip()
    return [source, commit]


def handler(root: Path, engine: list[str] | None = None):
    selected = lock_engine(root) if engine is None else engine

    class H(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code: int, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def error(self, code: int, msg: str):
            self.reply(code, json.dumps({"error": msg}, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def engine_changed(self):
            if lock_engine(root) == selected:
                return False
            self.error(409, "Loom's engine changed. Run ./loom open again to reopen the page with the current engine.")
            return True

        def answer(self, fn):
            """Re-read config and ledger on every request; fn returns data, sent as JSON; a command's refusal (die) becomes a 400 with the reason."""
            try:
                with contextlib.redirect_stdout(sys.stderr):
                    body = json.dumps(fn(Registry(root)), ensure_ascii=False)
                self.reply(200, body.encode("utf-8"), "application/json; charset=utf-8")
            except NotFound as x:
                self.error(404, str(x))
            except SystemExit as x:
                self.reply(400, json.dumps({"error": str(x.code)}, ensure_ascii=False).encode("utf-8"),
                           "application/json; charset=utf-8")
            except Exception as x:                      # unexpected errors must reply too, or nothing happens on the page
                self.reply(500, json.dumps({"error": f"Loom hit an error: {type(x).__name__}: {x}"}, ensure_ascii=False)
                           .encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            if self.engine_changed():
                return
            path = urlsplit(self.path).path
            if fn := data(path):
                return self.answer(fn)
            if f := static(path):
                return self.reply(200, f.read_bytes(), f"{TYPES[f.suffix]}; charset=utf-8")
            self.error(404, f"nothing at {path}")

        def do_POST(self):
            if self.engine_changed():
                return
            if urlsplit(self.path).path != "/judge":
                return self.error(404, f"nothing to post at {self.path}")
            # Accept JSON only: other web pages can't send such a request without a preflight, so other pages you have open can't judge on your behalf
            if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
                return self.reply(415, json.dumps({"error": "the request's Content-Type should be application/json"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            try:
                req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                id_, sets = str(req["id"]), dict(req["set"])
            except (ValueError, KeyError, TypeError):
                return self.reply(400, json.dumps({"error": 'the request body should be {"id": …, "set": {…}}'}, ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            self.answer(lambda reg: {"ok": judge(reg, id_, sets)})
    return H


def state_file(root: Path) -> Path:
    return Path(tempfile.gettempdir()) / f"loom-open-{hashlib.sha1(str(root).encode()).hexdigest()[:12]}.json"


def running(root: Path) -> dict:
    f = state_file(root)
    if not f.is_file():
        return {}
    try:
        st = json.loads(f.read_text())
        os.kill(st["pid"], 0)
        return st
    except (ValueError, KeyError, OSError):
        f.unlink(missing_ok=True)
        return {}


def serve(root: Path, port: int):
    os.environ["LOOM_HARNESS"] = "loom-page"            # the ledger commit records that this write came from Loom's own page
    os.environ.pop("LOOM_SESSION", None)
    engine = lock_engine(root)
    srv = HTTPServer(("127.0.0.1", port), handler(root, engine))
    f = state_file(root)
    f.write_text(json.dumps({"pid": os.getpid(), "port": srv.server_address[1], "engine": engine}))
    try:
        srv.serve_forever()
    finally:
        f.unlink(missing_ok=True)


def cmd_open(reg: Registry, a):
    root = reg.root
    if a.serve:
        return serve(root, a.port)
    st = running(root)
    if a.stop:
        if st:
            os.kill(st["pid"], signal.SIGTERM)
            state_file(root).unlink(missing_ok=True)
        print("Page stopped" if st else "Page isn't running")
        return
    if st and st.get("engine") != lock_engine(root):
        os.kill(st["pid"], signal.SIGTERM)
        state_file(root).unlink(missing_ok=True)
        st = {}
    if not st:
        subprocess.Popen([sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(root), "open", "--serve",
                          "--port", str(a.port)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        deadline = time.time() + 10
        while not (st := running(root)) and time.time() < deadline:
            time.sleep(0.05)
        if not st:
            die(f"the page didn't start (port {a.port} in use? try another: ./loom open --port 0)")
    url = f"http://127.0.0.1:{st['port']}/"
    if a.print_port:
        print(st["port"])
    else:
        print(f"Loom's page: {url} (what waits on you is at the top; stop with ./loom open --stop)")
    if not a.no_browser:
        webbrowser.open(url)
