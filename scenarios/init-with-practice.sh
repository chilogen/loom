# Scenario: whichever practice is chosen when creating a project, the scaffold and AGENTS.md come from that practice; not choosing gives the game-making practice, choosing another gives none of the game stuff
# Checks: design/project.md "core is the ledger's module; the practice is a module the project enables"
# Approved: quantuzo
fail() { echo "$*"; exit 1; }
words='thread|THREAD|TASK|BUILD|\bprototype\b|\bplaytest'

# Not chosen: the practice for making games (module weave), same as now
grep -Eq '^modules = \[.*"weave"' loom.toml || fail "a project created by default doesn't enable the game-making practice weave"
[ -d game ] && [ -f project/vision.md ] || fail "a project created by default doesn't have the game repository scaffold"
grep -q "thread" AGENTS.md || fail "in a project created by default, AGENTS.md doesn't introduce thread"
./loom new thread "parry" | grep -q "THREAD-0001" || fail "can't create a thread in a project created by default"

# Choose another practice: a module directory (manuscripts, editorial desk), with its own scaffold and project introduction
p="$GAME.practice/desk"
mkdir -p "$p/templates" "$p/scaffold/desk"
cat > "$p/module.toml" <<'T'
name = "desk"
version = "0.0.1"
summary = "manuscripts go through editing and press"

[who]
desk = "editorial desk"

[[kinds]]
name = "piece"
prefix = "PIECE"
dir = "desk/pieces"
template = "templates/piece.md"
loop = "desk"
statuses = ["draft", "printed"]
terminal = ["printed"]
done = "printed"
T
printf -- '---\nid: {{id}}\ntitle: {{title}}\nstatus: draft\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n' > "$p/templates/piece.md"
echo "This is a newspaper. Manuscripts are written under desk/, and need a signature before going to press." > "$p/AGENTS.base.md"
echo "# Style guide" > "$p/scaffold/desk/style.md"

paper="$GAME.paper"
python3 "$LOOM/loom.py" init "$paper" --practice "$p" >/dev/null || fail "another practice was chosen, and loom init didn't succeed"
cd "$paper"
[ -f desk/style.md ] || fail "the scaffold isn't the one that practice gives"
[ -e game ] || [ -e prototypes ] || [ -e project/vision.md ] && fail "another practice was chosen, yet the game repository scaffold was laid out"
grep -q "This is a newspaper" AGENTS.md || fail "AGENTS.md doesn't use that practice's introduction to the project"
grep -E "$words" AGENTS.md && fail "another practice was chosen, yet AGENTS.md still has words from the game-making practice"
[ -f project/extensions/desk/module.toml ] || fail "that practice didn't become this project's own extension"
./loom new piece "front page" | grep -q "PIECE-0001" || fail "can't create the deliverable that practice declares"
./loom new thread "parry" >/dev/null 2>&1 && fail "another practice was chosen, yet a thread can still be created"
./loom check >/dev/null || { ./loom check; fail "check fails for a new project with another practice chosen"; }
./loom sync --check >/dev/null || fail "in a new project with another practice chosen, the generated files aren't up to date"
exit 0
