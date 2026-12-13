---
title: Scan repo-wide references for breaking changes in Trace
trigger:
  events: [tool]
  tools: [shell]
  shell:
    - '(?:^|[;&|(][ \t]*)(?:\w+=\S*[ \t]+)*(?:\S*/)?loom[ \t]+write[ \t]+\S+[ \t]+(?:trace|@trace)\b'
    - '(?:^|[;&|(][ \t]*)(?:\w+=\S*[ \t]+)*(?:\S*/)?loom[ \t]+set\b[^;&|\n]*\btraced=yes\b'
deliver:
  as: inject
topic: dev.trace
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: './loom write REQ-1 trace'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'LOOM_ORDER=abc123 ./loom write REQ-1 trace'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: './loom set REQ-1 traced=yes'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'cd ws && LOOM_ORDER=abc123 ./loom set REQ-1 traced=yes'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom write REQ-1 design'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom set REQ-1 status=building'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cat > notes.md <<'EOF'\nRun ./loom write REQ-1 trace and ./loom set REQ-1 traced=yes\nEOF"}
---
Trace breaking-change check: if this requirement deletes or renames existing types, symbols, or files, alters public signatures, cross-module visibility, or layer contracts, or changes data, storage, or config schemas, verify that Trace records a repo-wide reference scan across production code (including glue and collaborators), tests, and config, script, or asset files — rather than relying only on files named in Design. If no breaking change is introduced, note that in Trace and proceed.
