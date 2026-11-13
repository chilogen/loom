# Scenario: the page's own files name no kind, prefix or gate of any practice; what a practice calls things reaches the page only as data
# Checks: REQ-2 design "The page knows engine words only"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
port=$(ex open --no-browser --port 0 --print-port) || fail "the page didn't start"
trap 'ex open --stop >/dev/null 2>&1' EXIT
words=$( { ex export --schema; python3 "$LOOM/loom.py" --root "$GAME" export --schema; } | python3 -c '
import json, sys
dec = json.JSONDecoder(); s = sys.stdin.read().strip(); i = 0; out = {"REQ", "requirement"}
while i < len(s):
    v, i = dec.raw_decode(s, i); i = len(s) - len(s[i:].lstrip())
    for n, k in v["kinds"].items():
        out |= {n, k["prefix"]} | {g["name"] for g in k["gates"]}
print("\n".join(sorted(out)))')
[ -n "$words" ] || fail "no practice words were collected"
page=$(python3 -c 'import sys,urllib.request; sys.stdout.write(urllib.request.urlopen(sys.argv[1]).read().decode())' "http://127.0.0.1:$port/")
files=$(echo "$page" | grep -oE '(src|href)="[^"#]+"' | sed -E 's/^(src|href)="//; s/"$//')
all="$page"
for f in $files; do all="$all
$(python3 -c 'import sys,urllib.request; sys.stdout.write(urllib.request.urlopen(sys.argv[1]).read().decode())' "http://127.0.0.1:$port/${f#/}")"; done
echo "$words" | while IFS= read -r w; do
  if [ -n "$w" ] && echo "$all" | grep -qw -- "$w"; then fail "the page's own files name the practice word \"$w\""; fi
done || exit 1
exit 0
