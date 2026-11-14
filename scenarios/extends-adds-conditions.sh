# Scenario: any practice can add entry conditions to a kind another module declares: a project extension requiring a field before a thread enters review makes the game practice refuse without it, and accept with it
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; behaves as if declared that way)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
mkdir -p "$EXAMPLE/project/extensions/sound"
printf 'name = "sound"\nversion = "0.1.0"\nsummary = "sound review"\n\n[[extends]]\nkind = "thread"\nrequired = { review = ["sound_by"] }\n' \
  > "$EXAMPLE/project/extensions/sound/module.toml"
ex add THREAD-2 fr text="flash cue 0.2 s before the parry" >/dev/null
ex add THREAD-2 ac text="flash appears 0.2 s before the judgment window" >/dev/null
out=$(ex set THREAD-2 status=review 2>&1) && fail "the thread entered review without the field the extension requires"
echo "$out" | grep -q "sound_by" || fail "the refusal doesn't name the field the extension requires: $out"
ex set THREAD-2 status=review sound_by=amy >/dev/null || fail "with the field filled, the thread still can't enter review"
ex show THREAD-2 | grep -q "status: review" || fail "the thread isn't in review"
exit 0
