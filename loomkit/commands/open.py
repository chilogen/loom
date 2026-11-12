"""./loom open: the human's entry point — a local page with the judgment cards waiting on you at the top; clicking an option posts it (the ledger records "by hand").

The page belongs to Loom and goes through no model. The server holds no state: every request re-reads the ledger, and killing it loses no facts.
The file recording the process ID is in the system temp directory, not the ledger. No authentication: it listens only locally, trust first.
"""
from __future__ import annotations

import contextlib
import hashlib
import html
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

from ..ledger.base import LOOM_DIR, die
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.judgments import judge, waiting
from .board import board


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loom</title>
<style>
body{font:15px/1.6 system-ui,sans-serif;max-width:860px;margin:0 auto;padding:16px;background:#f6f5f1;color:#222}
h1{font-size:18px} h2{font-size:15px;margin:28px 0 8px;color:#555}
.card{background:#fff;border:1px solid #d8d5cc;border-radius:8px;padding:14px 16px;margin:12px 0}
pre{white-space:pre-wrap;background:#f6f5f1;border-radius:6px;padding:10px;font-size:13px;overflow-x:auto}
.opt{display:flex;gap:12px;align-items:flex-start;margin:8px 0}
button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid #777;background:#222;color:#fff;cursor:pointer;white-space:nowrap}
small{color:#666} #msg{color:#b00020;white-space:pre-wrap}
@media(prefers-color-scheme:dark){body{background:#1c1c1a;color:#e6e4dc}.card{background:#262624;border-color:#444}
pre{background:#1c1c1a}button{background:#e6e4dc;color:#222}small,h2{color:#aaa}}
</style>
<h1>Waiting on you</h1><div id="msg"></div>__BODY__
<script>
async function judge(id, set){
  const msg = document.getElementById('msg');
  try {
    const r = await fetch('/judge', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, set})});
    if (r.ok) location.reload(); else msg.textContent = (await r.json()).error;
  } catch (x) { msg.textContent = 'the page server didn\'t respond, so this judgment wasn\'t posted (reopen with ./loom open)'; }
}
</script>"""


def render(reg: Registry) -> str:
    import argparse
    import io
    reg.ledger.refresh()
    pl = Pipeline(reg)
    w = waiting(reg, pl)
    e = html.escape
    out = []
    for c in w["judgments"]:
        opts = "".join(
            f"<div class=opt><button onclick='judge({e(json.dumps(c['id']))}, {e(json.dumps(o['set'], ensure_ascii=False))})'>"
            f"{e(o['name'])}</button><div>{e(o['then'])}<br><small>writes: {e(o['writes'])}</small></div></div>"
            for o in c["options"])
        out.append(f"<div class=card><b>{e(c['what'])}</b><pre>{e(c['basis']) or '(no basis declared)'}</pre>{opts}</div>")
    if not w["judgments"]:
        out.append("<p>No judgments waiting for you to decide on the spot.</p>")
    for g in w["others"]:
        out.append(f"<div class=card><b>{e(g['title'])}</b><pre>{e(chr(10).join(g['items']))}</pre></div>")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        board(reg, argparse.Namespace(write=False))
    out.append(f"<h2>Board</h2><pre>{e(buf.getvalue())}</pre>")
    return PAGE.replace("__BODY__", "\n".join(out))


def handler(root: Path):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code: int, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def answer(self, fn, ctype="application/json"):
            """Re-read config and ledger on every request; a command's refusal (die) becomes a 400 with the reason."""
            try:
                with contextlib.redirect_stdout(sys.stderr):
                    body = fn(Registry(root))
                self.reply(200, body.encode("utf-8"), f"{ctype}; charset=utf-8")
            except SystemExit as x:
                self.reply(400, json.dumps({"error": str(x.code)}, ensure_ascii=False).encode("utf-8"),
                           "application/json; charset=utf-8")
            except Exception as x:                      # unexpected errors must reply too, or nothing happens on the page
                self.reply(500, json.dumps({"error": f"Loom hit an error: {type(x).__name__}: {x}"}, ensure_ascii=False)
                           .encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            if self.path == "/judgments":
                def fn(reg):
                    reg.ledger.refresh()
                    return json.dumps(waiting(reg, Pipeline(reg)), ensure_ascii=False)
                self.answer(fn)
            elif self.path == "/":
                self.answer(render, "text/html")
            else:
                self.reply(404, b"{}", "application/json")

        def do_POST(self):
            if self.path != "/judge":
                return self.reply(404, b"{}", "application/json")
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
            self.answer(lambda reg: json.dumps({"ok": judge(reg, id_, sets)}, ensure_ascii=False))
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
    srv = HTTPServer(("127.0.0.1", port), handler(root))
    f = state_file(root)
    f.write_text(json.dumps({"pid": os.getpid(), "port": srv.server_address[1]}))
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
