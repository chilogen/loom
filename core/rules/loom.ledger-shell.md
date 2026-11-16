---
title: Don't edit deliverables in the ledger directly with the shell; use loom commands
trigger:
  events: [tool]
  tools: [shell]
  shell:
    - '\bsed\b[^|;&\n]*\s-[a-zA-Z]*i[^|;&\n]*\s[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?(?:\s|$|[|;&])'
    - '\bperl\b[^|;&\n]*\s-[a-zA-Z]*i[^|;&\n]*\s[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?(?:\s|$|[|;&])'
    - '>>?\s*[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?(?:\s|$|[|;&])'
    - '\btee\b[^|;&\n]*\s[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?(?:\s|$|[|;&])'
    - '\b(?:mv|rm|touch|truncate)\b[^|;&\n]*\s[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?(?:\s|$|[|;&])'
    - '\bcp\b[^|;&\n]*\s[''"]?(?:[^\s|;&''"]*\.ledger/|pipeline/)[^\s''"|;&#]*[''"]?\s*(?:$|[|;&\n])'
    - '\b(?:python3?|node|ruby)\b[\s\S]*(?:open\(|Path\(|[\n;]\s*\w+\s*=|-c\s*[''"]\s*\w+\s*=)\s*[''"](?:[^''"\s]*\.ledger/|pipeline/)\w[\s\S]*(?:\.write_text\(|\.writelines?\(|open\([^)]*[''"][wa]|\.unlink\(|\.rename\(|writeFileSync|File\.write)'
deliver:
  as: block
topic: loom.ledger
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: "sed -i 's/status: doing/status: review/' .ledger/pipeline/tasks/TASK-3-dash.md"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "echo '- FB-4 [major] x' >> .ledger/pipeline/builds/BUILD-2-v0-2-0.md"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "cat > pipeline/threads/THREAD-9-x.md <<'EOF'\n---\nid: THREAD-9\n---\nEOF"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "python3 - <<'EOF'\np='.ledger/pipeline/threads/THREAD-1-a.md'; s=open(p).read(); open(p,'w').write(s.replace('[ ]','[x]'))\nEOF"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "python3 - <<'PY'\nfrom pathlib import Path\np=next(Path('pipeline/builds').glob('*-BUILD-1*')); p.write_text(p.read_text() + 'x')\nPY"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "rm /repo/.ledger/pipeline/tasks/TASK-4-x.md"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "sed -i 's/a/b/' .ledger/requirements/5-REQ-21-ledger-ref.md"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "echo x >> .ledger/requirements/5-REQ-21-ledger-ref.md"}
  - expect: hit
    event: {kind: tool, tool: shell, shell: "python3 -c \"from pathlib import Path; Path('.ledger/BOARD.md').write_text('x')\""}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cp .ledger/requirements/5-REQ-21-ledger-ref.md /tmp/r.md"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "./loom add BUILD-2 fb severity=major text=x suggest=to-fix why=y"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "jitr unit replay x --json | python3 -c \"import re,sys; s=sys.stdin.read(); print([m.start() for m in re.finditer(r'pipeline/', s)], s.replace('\\n',' ')[:80])\""}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "python3 -c \"print(open('.ledger/pipeline/tasks/TASK-1-a.md').read())\""}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "grep -n status .ledger/pipeline/tasks/*.md | head"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cp .ledger/pipeline/builds/BUILD-1-a.md /tmp/b.md"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cat > README.md <<'EOF'\nDon't rm deliverables; the ledger is under `pipeline/`\nEOF"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "python3 - <<'PY'\np='loom.py'; s=open(p).read().replace('a', '\"pipeline/BOARD.md\"'); open(p,'w').write(s)\nPY"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "python3 - <<'PY'\np='rules/x.md'; s=open(p).read(); s=s.replace('a', 'cp .ledger/pipeline/builds/B.md /tmp'); open(p,'w').write(s)\nPY"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "sed -i 's/a/b/' docs/examples/pipeline/threads/THREAD-1-dash-parry.md"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "python3 - <<'PY'\nfrom pathlib import Path\np=Path('docs/20-modules.md'); t=p.read_text()\nt=t.replace('a', 'dir = \"pipeline/assets\"'); p.write_text(t)\nPY"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "sed -i 's#dir = \"project/decisions\"#dir = \"pipeline/decisions\"#' project/extensions/levels/module.toml"}
---
Nothing in the ledger snapshot (`.ledger/`, any directory in it) is changed with the shell. Status, creation and gate fields go through `./loom set` / `./loom new`; numbered entries through `./loom add` / `./loom resolve`; a section of free text (body) through `./loom write <ID> <section>` (content from stdin, replacing the whole section). `.ledger/` is only a read-only snapshot: edits aren't posted, and the next `./loom` overwrites them.
