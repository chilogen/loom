---
title: In game projects, don't dig through .loom/ with the shell; open a snag instead
trigger:
  events: [tool]
  tools: [shell]
  shell: ['(?:^|[;&|(]\s*|\bxargs\s+)(?:cat|less|more|head|tail|grep|egrep|rg|ag|sed|awk|find|ls|tree|bat|wc|nl|strings|xxd)\b[^;&|\n]*?(?:^|[\s''"=:/])\.loom(?:/|[\s''"]|$)']
deliver:
  as: block
topic: loom.sealed
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'cat .loom/core/docs/00-overview.md'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'grep -rn "def cmd_show" .loom/loomkit'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'cd game && ls ../.loom/modules'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom show TASK-0003'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cat > notes.md <<'EOF'\nDon't grep through .loom/; use ./loom -h\nEOF"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'cat .ledger/pipeline/tasks/TASK-0003-x.md'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'grep -rn loom project/tech-stack.md'}
---
{{include:_lib/sealed.md}}
