# Scenario: every ledger commit says what it did with trailers (which deliverable it wrote, which kind of event, who judged); gate judgments can be listed from trailers alone; ./loom history can filter across deliverables by event and by person; commit messages hold only English and identifiers; one command writing several entries is one commit, and history folds consecutive entries of the same kind into one line
# Checks: design/two-histories.md "A ledger commit can say what it did"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
./loom new requirement "readable page" >/dev/null && ./loom new requirement "opens offline" >/dev/null || fail "can't create requirements"
token=$(./loom order REQ-0001 --as developer | jget token) || fail "can't take the requirement's order"
echo "Every judgment card on the page is self-contained." | LOOM_ORDER=$token ./loom write REQ-0001 design >/dev/null || fail "can't write the design"
LOOM_ORDER=$token LOOM_GATE_BY=quantuzo ./loom set REQ-0001 design_by=quantuzo >/dev/null || fail "the human confirmed the design, but it can't be recorded"
LOOM_GATE_BY=quantuzo ./loom set REQ-0002 priority=high >/dev/null || fail "a human can't set the priority"

# Every ledger commit carries Loom-Id and Loom-Event
log() { git log refs/loom/ledger --format="%H%x1f%(trailers:key=Loom-Id,valueonly,separator=%x2c)%x1f%(trailers:key=Loom-Event,valueonly,separator=%x2c)%x1f%(trailers:key=Loom-Gate-By,valueonly,separator=%x2c)" "$@"; }
first=$(git rev-list --max-parents=0 refs/loom/ledger)
log "$first..refs/loom/ledger" | awk -F'\x1f' '$2=="" || $3=="" {print; bad=1} END {exit bad}' ||
  fail "some ledger commits don't state the deliverable or event: $(git log --format='%h %s' refs/loom/ledger)"

# List gate judgments from trailers alone, without reading titles or files: which deliverable, who
gates=$(log | awk -F'\x1f' '$3 ~ /^gate/ {print $2, $4}')
echo "$gates" | grep -q "REQ-0001 quantuzo" || fail "from trailers alone, quantuzo's gate judgment on REQ-0001 can't be found: $gates"
echo "$gates" | grep -q "REQ-0002" && fail "setting priority was recorded as a gate: $gates"
git log -1 --format=%B "$(log | awk -F'\x1f' '$3 ~ /^gate/ {print $1; exit}')" | grep -q "Loom-Basis" ||
  fail "the gate event didn't carry its basis of the time"
log | awk -F'\x1f' '$2=="REQ-0001" && $3 ~ /^claim|^order/' | grep -q . || fail "the claim wasn't recorded as a claim or order event"

# ./loom history filters across deliverables by event and by person
out=$(./loom history --event gate) || fail "./loom history --event doesn't work"
echo "$out" | grep -q "REQ-0001" || fail "filtering by event doesn't find REQ-0001's gate: $out"
echo "$out" | grep -q "REQ-0002" && fail "filtering by gate found the priority setting: $out"
out=$(./loom history --by quantuzo) || fail "./loom history --by doesn't work"
echo "$out" | grep -q "REQ-0001" && echo "$out" | grep -q "REQ-0002" || fail "filtering by person doesn't find all of quantuzo's judgments: $out"
# Commit messages hold only English and identifiers: no Chinese characters, no copying of free text like titles or said
han() { python3 -c 'import sys,re; sys.exit(0 if re.search(r"[\u4e00-\u9fff]", sys.stdin.read()) else 1)'; }
git log --format=%B refs/loom/ledger | han && fail "the ledger's commit messages have Chinese characters: $(git log --format=%s refs/loom/ledger)"

# One command writing several entries: one commit; entry events record the entry's name, not its display name
n=$(git rev-list --count refs/loom/ledger)
./loom add REQ-0002 said text="must be viewable offline" text="must be viewable on a phone" >/dev/null || fail "one command can't write several said entries"
[ "$(git rev-list --count refs/loom/ledger)" = $((n + 1)) ] || fail "one command writing several entries added more than one ledger commit"
./loom show REQ-0002 | grep -q "must be viewable offline" && ./loom show REQ-0002 | grep -q "must be viewable on a phone" || fail "not all the entries one command wrote were recorded"
git log -1 --format=%s refs/loom/ledger | grep -q "add said" || fail "the title isn't add said: $(git log -1 --format=%s refs/loom/ledger)"
git log -1 --format=%B refs/loom/ledger | grep -q "^Loom-Entry: said$" || fail "the entry event didn't record the entry's name"

# Folded when viewed: consecutive entry events of the same kind are one line, stating the count; the history itself is not merged
./loom add REQ-0002 said text="bigger text" >/dev/null || fail "can't record said"
[ "$(git rev-list --count refs/loom/ledger)" = $((n + 2)) ] || fail "two writes were merged into one commit"
out=$(./loom history REQ-0002) || fail "./loom history doesn't work"
[ "$(echo "$out" | grep -c "said")" = 1 ] || fail "three consecutive said entries weren't folded into one line: $out"
echo "$out" | grep "said" | grep -q "3" || fail "the folded line doesn't state the count: $out"
exit 0
