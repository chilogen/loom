# Scenario: a deliverable states which concepts it's about; asking ./loom by concept finds the related ones; when creating, existing ones with the same concept are listed on the spot
# Checks: design/project.md "Rules that hold on both sides exist only once" (find by concept)
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
./loom new thread "parry" --set about=parry,feel >/dev/null || fail "can't write which concepts it's about when creating"
./loom new thread "dash" --set about=feel >/dev/null || fail "can't write which concepts it's about when creating"
./loom new thread "save" >/dev/null

out=$(./loom about feel) || fail "can't look up by concept"
echo "$out" | grep -q "THREAD-0001" && echo "$out" | grep -q "THREAD-0002" || fail "looking up by concept didn't find all related deliverables"
echo "$out" | grep -q "THREAD-0003" && fail "looking up by concept found an unrelated deliverable"
./loom about parry | grep -q "THREAD-0002" && fail "looking up by concept found an unrelated deliverable"
./loom about online | grep -q "THREAD" && fail "no deliverable is about this concept, yet something was found"
# Without a concept: which concepts are in use and how many deliverables each has (check for an existing word before writing a new one)
./loom about | grep -q "feel.*2" && ./loom about | grep -q "parry.*1" || fail "can't list which concepts are in use"

# Check for duplicates before writing something new: when creating, list existing ones with the same concept
./loom new thread "parry retune" --set about=parry | grep -q "THREAD-0001" || fail "creating didn't list the existing deliverables with the same concept"
./loom set THREAD-0003 about=save >/dev/null || fail "can't add which concepts it's about later"
./loom about save | grep -q "THREAD-0003" || fail "the added concept can't be found"
exit 0
