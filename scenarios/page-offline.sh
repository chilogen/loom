# Scenario: ./loom open serves the page and every file it references from the engine itself; nothing is loaded from the network
# Checks: REQ-2 design "Static front end"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
port=$(ex open --no-browser --port 0 --print-port) || fail "the page didn't start"
trap 'ex open --stop >/dev/null 2>&1' EXIT
get() { python3 -c 'import sys,urllib.request; sys.stdout.write(urllib.request.urlopen(sys.argv[1]).read().decode())' "http://127.0.0.1:$port$1"; }
page=$(get /) || fail "GET / didn't answer"
echo "$page" | grep -qi "<html\|<!doctype" || fail "GET / isn't an HTML page"
refs=$(echo "$page" | grep -oE '(src|href)="[^"#]+"' | sed -E 's/^(src|href)="//; s/"$//')
[ -n "$refs" ] || fail "the page references no files of its own (styles and script should be separate static files)"
for r in $refs; do
  case "$r" in http:*|https:*|//*) fail "the page loads $r from the network";; esac
  body=$(get "/${r#/}") || fail "the page references $r but the server doesn't serve it"
  echo "$body" | grep -qE "(src=|href=|url\(|import[^;]*from|import\(|fetch\()[[:space:]]*[\"']?(https?:)?//" &&
    fail "$r loads something from the network"
done
exit 0
