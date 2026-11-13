# Scenario: a requirement refined in conversation (its wanted, design and scenarios written, the design confirmed and the scenarios approved by a human) stays "wanted" with nobody on it; refining isn't starting. With both gates passed it can enter building unclaimed, and taking it then records only who
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — each verb changes only what it names: writing changes content, claiming records who
# Approved: quantuzo
. "$LOOM/scenarios/lib"
framework
# A conversation without an order: write a section through ./loom write, never by editing the file
write() { echo "$3" | ./loom write "$1" "$2" >/dev/null || fail "./loom write can't write $2 without anyone claiming the requirement"; }
untouched() {
  ./loom show REQ-1 | grep -q "status: wanted" || fail "$1 changed the requirement's status"
  ./loom show REQ-1 | grep -Eq "^owner: *$" || fail "$1 claimed the requirement: $(./loom show REQ-1 | grep '^owner:')"
}

./loom new requirement "readable page" >/dev/null || fail "can't create requirements"
write REQ-1 want "Judgment cards can be read without opening other files."
untouched "writing what's wanted"
write REQ-1 design "Every judgment card on the page is self-contained."
untouched "writing the design"
./loom next human | grep -q "REQ-1" || fail "a design drafted in conversation isn't waiting on a human to confirm it"

# The human confirms the design drafted in conversation: nobody had to claim the requirement first
LOOM_GATE_BY=quantuzo ./loom set REQ-1 design_by=quantuzo >/dev/null || fail "the human can't confirm a design drafted in conversation without anyone claiming the requirement"
untouched "confirming the design"
write REQ-1 scenarios "- scenarios/todo/page-self-sufficient.sh"
untouched "writing the scenarios"
LOOM_GATE_BY=quantuzo ./loom set REQ-1 scenarios_by=quantuzo >/dev/null || fail "the human can't approve scenarios drafted in conversation without anyone claiming the requirement"
untouched "approving the scenarios"
./loom next human | grep -q "REQ-1" && fail "after the design was confirmed and the scenarios approved, the requirement still waits on a human"

# Entering building checks only the two gates: the owner isn't a gate
./loom next | grep -q "REQ-1" || fail "the refined requirement isn't in the to-dos for someone to take"
./loom set REQ-1 status=building >/dev/null || fail "the design is confirmed and the scenarios approved, yet a requirement nobody has claimed can't go to building"
./loom show REQ-1 | grep -q "status: building" || fail "the requirement didn't enter building"
./loom show REQ-1 | grep -Eq "^owner: *$" || fail "going to building claimed the requirement"

# Taking it in building records who, and the status stays
./loom order REQ-1 --as developer >/dev/null || fail "can't take the order of a building requirement nobody has claimed"
./loom show REQ-1 | grep -q "owner: developer" || fail "taking the order didn't record who is on it"
./loom show REQ-1 | grep -q "status: building" || fail "taking the order changed the requirement's status"
exit 0
