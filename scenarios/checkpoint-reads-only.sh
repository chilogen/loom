# Scenario: ./loom checkpoint writes nothing to the ledger: it lists the deliverables this session wrote (by the session recorded on ledger commits, not by a boundary mark), gives the same answer however often it's run, and still says where each kind of decision is written back; with no session known, it lists what this author wrote recently
# Checks: REQ-17 "Design": reading never writes the ledger; "this session" is computed from Loom-Session
# Approved: quantuzo
. "$LOOM/scenarios/lib"
unset CLAUDE_CODE_SESSION_ID CLAUDECODE LOOM_SESSION      # whoever runs the scenarios doesn't lend their session
ledger() { git -C "$EXAMPLE" rev-parse refs/loom/ledger; }
LOOM_SESSION=other ex add THREAD-1 fr text="dash stays at 3 tiles" >/dev/null || fail "another session can't write a functional requirement"
LOOM_SESSION=this ex add THREAD-2 fr text="the cue flashes red" >/dev/null || fail "this session can't write a functional requirement"

# A read: the ledger doesn't move
before=$(ledger)
out=$(LOOM_SESSION=this ex checkpoint) || fail "./loom checkpoint failed"
[ "$(ledger)" = "$before" ] || fail "./loom checkpoint wrote to the ledger: $(git -C "$EXAMPLE" log -1 --format=%s refs/loom/ledger)"

# This session is the session on the ledger commits
echo "$out" | grep -q "THREAD-2" || fail "the deliverable this session wrote isn't listed: $out"
echo "$out" | grep -q "THREAD-1" && fail "a deliverable another session wrote is listed as this session's: $out"
echo "$out" | grep -q "./loom resolve <ID>#<entry>" || fail "the reconciliation no longer says where each kind of decision is written back: $out"

# No boundary: running it again gives the same answer; a session that wrote nothing lists nothing
again=$(LOOM_SESSION=this ex checkpoint)
[ "$again" = "$out" ] || fail "running ./loom checkpoint again gave a different answer: $again"
LOOM_SESSION=fresh ex checkpoint | grep -q "THREAD-2\|THREAD-1" && fail "a session that wrote nothing is shown others' deliverables"

# No session known: fall back to this author's recent writes
out=$(ex checkpoint) || fail "./loom checkpoint failed without a session"
echo "$out" | grep -q "THREAD-2" && echo "$out" | grep -q "THREAD-1" || fail "without a session, this author's recent writes aren't listed: $out"
[ "$(ledger)" = "$before" ] || fail "./loom checkpoint wrote to the ledger"
exit 0
