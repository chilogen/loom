---
title: Gate fields and snag handoffs only with a human's explicit go-ahead, naming who
trigger:
  events: [tool]
  tools: [shell]
  shell: ['(?:^|[;&|(]\s*)(?:\w+=\S*\s+)*(?:\S*/)?loom\s+set\b[^;&|]*\b(convention_by|decided_by|design_by|resolved_by|scenario_by|scenarios_by)=\S', '(?:^|[;&|(]\s*)(?:\w+=\S*\s+)*(?:\S*/)?loom\s+snag\s+send\b']
deliver:
  as: block
topic: loom.gate
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: './loom set REQ-1 status=building design_by=director'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: './loom snag send SNAG-1'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'cd game && ./loom set REQ-2 status=dropped decided_by=director'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom set REQ-3 status=done'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: "cat > notes.md <<'EOF'\nHand over with `./loom snag send`, confirm with `./loom set REQ-1 convention_by=x`\nEOF"}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom new snag "order doesn''t say where workspaces grow from" --from REQ-3'}
---
```python3 jitr-judge
import json, re, sys
ev = json.load(sys.stdin)
cmd = ev.get("event", ev).get("shell") or ""
FIELDS = ['convention_by', 'decided_by', 'design_by', 'resolved_by', 'scenario_by', 'scenarios_by']
CMD = r"(?:^|[;&|(]\s*)(?:\w+=\S*\s+)*(?:\S*/)?loom\s+"                     # only loom in command position counts, not text in heredocs or quotes
hit = "LOOM_GATE_BY=" not in cmd and (re.search(CMD + r"snag\s+send\b", cmd) or any(
    re.search(CMD + r"set\b[^;&|]*\b" + re.escape(f) + r"=\S", cmd) for f in FIELDS))
sys.exit(0 if hit else 1)
```
Confirming a design, approving scenarios, triaging feedback, dropping a requirement and confirming a team-wide convention (`convention_by`) are human judgments; so is handing a snag upstream (`./loom snag send`, which opens an issue upstream under the human's GitHub identity). Only if the human said explicitly in this conversation "pass it for me" may you fill it in on their behalf, stating who authorized it before the command: `LOOM_GATE_BY=<human-name> ./loom …`. Without authorization, stop and tell the human the options and your suggestion.
