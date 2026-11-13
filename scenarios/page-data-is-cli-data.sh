# Scenario: what the page server returns is what the commands show, for any practice: cards = next human --json, a deliverable = export <ID>, the board lists the same deliverables and statuses as ./loom board; an unknown ID gets 404 with a reason
# Checks: REQ-2 design "One source for data", "Server"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
thread_in_review
port=$(ex open --no-browser --port 0 --print-port) || fail "the page didn't start"
trap 'ex open --stop >/dev/null 2>&1' EXIT
get() { python3 -c '
import sys, json, urllib.request, urllib.error
try: r = urllib.request.urlopen(sys.argv[1]); code, body = r.status, r.read()
except urllib.error.HTTPError as e: code, body = e.code, e.read()
print(code); print(json.dumps(json.loads(body), sort_keys=True, ensure_ascii=False))' "http://127.0.0.1:$port$1"; }
same() { python3 -c 'import json,sys; sys.exit(json.loads(sys.argv[1]) != json.loads(sys.argv[2]))' "$1" "$2"; }

r=$(get /judgments) && [ "$(echo "$r" | head -1)" = 200 ] || fail "GET /judgments didn't answer"
same "$(echo "$r" | tail -1)" "$(ex next human --json)" || fail "the page's judgment cards differ from ./loom next human --json"

r=$(get /doc/THREAD-2) && [ "$(echo "$r" | head -1)" = 200 ] || fail "GET /doc/THREAD-2 didn't answer"
same "$(echo "$r" | tail -1)" "$(ex export THREAD-2)" || fail "the page's THREAD-2 differs from ./loom export THREAD-2"

r=$(get /schema) && [ "$(echo "$r" | head -1)" = 200 ] || fail "GET /schema didn't answer"
same "$(echo "$r" | tail -1)" "$(ex export --schema)" || fail "the page's schema differs from ./loom export --schema"

r=$(get /board) && [ "$(echo "$r" | head -1)" = 200 ] || fail "GET /board didn't answer"
b=$(echo "$r" | tail -1)
cli=$(ex board)
for id in $(echo "$cli" | grep -oE '^\| [A-Z]+-[0-9]+ \| [a-z-]+ ' | awk '{print $2"="$4}'); do
  echo "$b" | python3 -c '
import json, sys
want_id, want_status = sys.argv[1].split("=")
def walk(v):
    if isinstance(v, dict):
        if v.get("id") == want_id and v.get("status") == want_status: return True
        return any(walk(x) for x in v.values())
    if isinstance(v, list): return any(walk(x) for x in v)
    return False
sys.exit(0 if walk(json.load(sys.stdin)) else 1)' "$id" || fail "./loom board shows $id but the page's board doesn't (with that status)"
done

r=$(get /doc/NOPE-999)
[ "$(echo "$r" | head -1)" = 404 ] || fail "an unknown ID didn't get 404"
echo "$r" | tail -1 | jget error >/dev/null || fail "the 404 for an unknown ID carries no reason"

# ./loom board's own output is unchanged by sharing its data with the page
echo "$cli" | grep -q "^# Board" && echo "$cli" | grep -q "| ID | Status | Title | Owner |" || fail "./loom board's text output changed"
exit 0
