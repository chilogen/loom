# Scenario: after a review sends work back, the driver keeps dispatching: the implementer changes it again, the reviewer reviews again, until the task is done
# Checks: design/posting.md "Driving is a program" — where things stand is all in the ledger; one send-back shouldn't stall the flow waiting for a timeout
# Approved: quantuzo
. "$LOOM/scenarios/lib"
# Fake harness: the implementer takes the task to "awaiting review"; the reviewer sends it back the first time (per the review role's practice: back to todo, owner cleared) and passes it the second time.
cat > "$EXAMPLE/fake-harness" <<'SH'
#!/bin/sh
id=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "$1")
role=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["as"])' "$1")
token=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$1")
loom() { LOOM_ORDER=$token python3 "$LOOM/loom.py" --root "$EXAMPLE" "$@"; }
case $role in
  implementer) loom add "$id" approach text="update the collision layer when ownership switches" && loom add "$id" evidence text="tests pass" \
                 && loom add "$id" fix fb=BUILD-0001#FB-2 repro="flies toward the wall after bouncing" cause="collision layer not updated after ownership switch" before="regression test fails" after="regression test passes" \
                 && loom set "$id" status=review ;;
  reviewer)    if [ -f "$EXAMPLE/.rejected-once" ]; then loom add "$id" review verdict=pass && loom set "$id" status=done
               else touch "$EXAMPLE/.rejected-once"
                 loom add "$id" review verdict=reject text="edge cases not covered" && loom set "$id" status=todo owner=; fi ;;
esac
SH
chmod +x "$EXAMPLE/fake-harness"
out=$(LOOM_RUN="$EXAMPLE/fake-harness {order}" ex run) || fail "the driver didn't stop normally"
ex show TASK-0004 | grep -q "reject" || fail "the review never sent it back, so this scenario checked nothing"
ex show TASK-0004 | grep -q "status: done" || fail "after one review send-back, the task wasn't carried on to done"
echo "$out" | grep -q "only things waiting on a human remain" || fail "when stopping, it doesn't say it's waiting on a human"
