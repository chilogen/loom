**Performance rules (perf-budget)**
- Before a build enters ready it's automatically checked against `project/perf-budget.toml`; when over budget, open a TASK for each item over budget; don't change the budget. Only humans may adjust the budget.
- If no capture command is configured yet, ask planner to split out a `lane: tool` TASK to implement it.
