# Loom roadmap

Designs humans confirmed but not yet implemented. One line each, recording only pointers: which section of which design, matching which scenario. Delete an item once implemented.

## To implement

- Orders: `design/posting.md` "Order: one role, one ID, one claim"; scenarios `scenarios/todo/order-complete.sh`, `scenarios/todo/stale-order-rejected.sh`
- The entry point for judgments: `design/posting.md` "Doing and judging each have their own entry", "Trust first"; scenarios `scenarios/todo/by-hand.sh`, `scenarios/todo/said-in-chat.sh`, `scenarios/todo/judgment-binds-version.sh`, `scenarios/todo/judgment-self-sufficient.sh`
- The driver: `design/posting.md` "Driving is a program", "The harness is a swappable executor"; scenario `scenarios/todo/run-until-human.sh`
