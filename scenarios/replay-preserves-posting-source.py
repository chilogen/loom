# Scenario: synchronizing from another conversation preserves each offline posting's source, absent sessions and the order's original issuance reference
# Checks: REQ-11 "Keep the order's initial source and each later write separate" and "Make sources readable without adding a conversation service"
# Approved: quantuzo
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

framework()
config = Path("loom.toml")
write(config, config.read_text().replace("push = false", "push = true"))
git("commit", "-q", "-am", "enable synchronization")
loom("new", "requirement", "an offline order")
remote = str(GAME) + ".remote.git"
git("init", "-q", "--bare", remote)
git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("ledger", "sync")
other = str(GAME) + ".second"
git("clone", "-q", remote, other)
other_env = {"XDG_CACHE_HOME": str(GAME) + ".machine2"}
loom("setup", cwd=other, env=other_env)
base = git("rev-parse", "refs/loom/ledger").strip()
git("remote", "set-url", "origin", str(GAME) + ".unavailable")
order = json.loads(loom("order", "REQ-1", "--as", "developer",
                        env={"LOOM_HARNESS": "claude", "LOOM_SESSION": "original-issuer"}))
loom("add", "REQ-1", "said", "text=offline with a session",
     env={"LOOM_ORDER": order["token"], "CODEX_THREAD_ID": "offline-codex"})
loom("add", "REQ-1", "said", "text=offline with no session",
     env={"LOOM_ORDER": order["token"], "LOOM_HARNESS": "custom-tool"})
loom("add", "REQ-1", "said", "text=offline unknown source", env={"LOOM_ORDER": order["token"]})
before = git("log", "--reverse", "--format=%B%x1e", base + "..refs/loom/ledger")
loom("add", "REQ-1", "said", "text=remote moved while the order was offline",
     cwd=other, env=dict(other_env, LOOM_HARNESS="claude", LOOM_SESSION="remote-writer"))
git("remote", "set-url", "origin", remote)
loom("ledger", "sync", env={"CODEX_THREAD_ID": "synchronizer-conversation"})
after = git("log", "--reverse", "--format=%B%x1e", base + "..refs/loom/ledger")


def provenance(log):
    return [tuple(line for line in message.splitlines()
                  if line.startswith(("Loom-Harness:", "Loom-Session:", "Loom-Agent:")))
            for message in log.split("\x1e") if "Loom-Command:" in message]


original = provenance(before)
replayed = provenance(after)
assert replayed[1:] == original, (before, after)
absent(after, "synchronizer-conversation")
assert ("Loom-Harness: custom-tool", "Loom-Agent: developer") in replayed, after
assert ("Loom-Harness: unknown", "Loom-Agent: developer") in replayed, after
stored = json.loads(git("show", "refs/loom/ledger:orders/REQ-1.developer.json"))
assert stored["token"] == order["token"]
assert stored.get("issued_from") == {"harness": "claude", "session": "original-issuer"}, stored
history = loom("history", "REQ-1")
contains(history, "original-issuer")
contains(history, "offline-codex")
absent(history, "synchronizer-conversation")
