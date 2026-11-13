# Scenario: the wrap-up reminder at the end of a turn appears only when the AI's last reply names a deliverable that exists in this project's ledger; chat, ID-shaped words that aren't deliverables here, and deliverables that don't exist get no reminder
# Checks: REQ-17 "Design": the wrap-up reminder appears only when the turn is about a deliverable
# Approved: quantuzo
. "$LOOM/scenarios/lib"
command -v jitr >/dev/null || fail "jitr isn't installed: the end-of-turn reminder is delivered by jitr, so this scenario needs it"
./loom setup >/dev/null || fail "./loom setup didn't succeed"
./loom new thread "parry" | grep -q "THREAD-1" || fail "can't create a thread"

# The end of a turn, as the harness hands it to jitr: the AI's last reply this turn (each turn its own session, so none is suppressed as already reminded)
n=0
reminded() {
  n=$((n + 1))
  msg=$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1")
  printf '{"hook_event_name":"Stop","session_id":"turn-%s","cwd":"%s","last_assistant_message":%s,"stop_hook_active":false}' "$n" "$PWD" "$msg" |
    jitr hook --harness claude-code | grep -q "loom.checkpoint"
}
reminded "Done: THREAD-1's parry window is now 0.2 s, as you said." || fail "the reply names an existing deliverable, yet there's no reminder"
reminded "OK, the dash distance is now 4 tiles." && fail "a reply naming no deliverable got a reminder"
reminded "Python follows PEP-8; status codes are in RFC-9110." && fail "ID-shaped words that aren't deliverables here got a reminder"
reminded "THREAD-9 would be the next one, if you want it." && fail "a reply naming a deliverable that doesn't exist got a reminder"
exit 0
