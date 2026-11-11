# Scenario: with no conversation open, the driver still finishes what can be done; it stops by itself when only human work is left
# Checks: design/posting.md "Driving is a program", "The harness is a swappable executor"
# Approved: quantuzo
. "$LOOM/scenarios/lib"
# A fake harness: given an order, it takes the task to "awaiting review"; given a review order, it passes it. Which harness is used is just a launch command.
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
  reviewer)    loom add "$id" review verdict=pass && loom set "$id" status=done ;;
esac
SH
chmod +x "$EXAMPLE/fake-harness"
out=$(LOOM_RUN="$EXAMPLE/fake-harness {order}" ex run) || fail "the driver didn't stop normally"
ex show TASK-0004 | grep -q "status: done" || fail "the task wasn't finished"
echo "$out" | grep -q "only things waiting on a human remain" || fail "when stopping, it doesn't say it's waiting on a human"
ex run | grep -q "only things waiting on a human remain" || fail "running again should do nothing"
