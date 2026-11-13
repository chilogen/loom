# Scenario: a deliverable's ledger copy holds no sections the practice records in the work record; ./loom export carries the work record, so the page shows how it was made
# Checks: REQ-2 design "Work record on the page"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
out=$(ex new task "work record probe" --from THREAD-1) || fail "a task couldn't be created: $out"
id=$(echo "$out" | grep -oE 'TASK-[0-9]+' | head -1)
[ -n "$id" ] || fail "no task ID in: $out"
path=$(ex export "$id" | jget path)
grep -qE '@(approach|evidence)' "$EXAMPLE/$path" && fail "the new task's ledger copy still has the work-record sections (approach, evidence)"
ex add "$id" approach text="probe-approach-text" >/dev/null || fail "an approach couldn't be added"
grep -q "probe-approach-text" "$EXAMPLE/$path" && fail "the approach was written into the ledger instead of the work record"
ex export "$id" | grep -q "probe-approach-text" || fail "./loom export $id doesn't carry the work record"
exit 0
