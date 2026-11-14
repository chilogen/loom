# Scenario: an extension can only add: two practices setting where the same kind merges are refused, naming both; an extension that tries to change a kind's statuses, or names a status the kind doesn't have, is refused
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; what a kind is can't be extended)
# Approved: quantuzo
. "$LOOM/scenarios/lib"
ext() { mkdir -p "$EXAMPLE/project/extensions/$1" && printf 'name = "%s"\nversion = "0.1.0"\nsummary = "x"\n\n[[extends]]\nkind = "task"\n%s\n' "$1" "$2" \
  > "$EXAMPLE/project/extensions/$1/module.toml"; }
gone() { rm -rf "$EXAMPLE/project/extensions/$1"; }

ext alpha 'merge = { at = "done", into = "main" }'
ext beta 'merge = { at = "done", into = "main" }'
out=$(ex next 2>&1) && fail "two extensions both set where tasks merge, and nothing refused"
echo "$out" | grep -q "alpha" && echo "$out" | grep -q "beta" || fail "the refusal doesn't name both modules: $out"
gone beta
ex next >/dev/null || fail "one extension setting where tasks merge was refused"
gone alpha

ext gamma 'statuses = ["todo", "done"]'
ex next >/dev/null 2>&1 && fail "an extension changed what a kind is (its statuses)"
gone gamma
ext delta 'required = { shipped = ["x"] }'
ex next >/dev/null 2>&1 && fail "an extension named a status the kind doesn't have"
exit 0
