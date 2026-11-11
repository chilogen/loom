# Loom roadmap

Designs humans confirmed but not yet implemented. One line each, recording only pointers: which section of which design, matching which scenario. Delete an item once implemented.

## To implement

None yet.

## Design confirmed, scenarios still missing

Can't be started directly: first write scenarios for a human to approve; once approved, move to "To implement".

- The project decides which judgments must be by hand: `design/posting.md` "Doing and judging each have their own entry"
- `./loom open` opens the human's conversation per project config, with the page beside it: `design/posting.md` "Shape"
- Several orders running in parallel: `design/posting.md` "Shape"
- A ladder: `design/posting.md` "A ladder"
- Provenance beyond just "by hand" and "by proxy", with entry conditions able to require provenance: `design/posting.md` "The ledger records provenance"
- Session locator: `design/posting.md` "Two kinds of record, each recording one thing"
- MCP connection: `design/posting.md` "`./loom` explains everything itself"
- dsh connection: `design/posting.md` "In dsh"
- Warp: `design/weave.md`

## No design yet

Raised, with nobody having decided whether to do it. To do one, first write the design for a human to confirm; don't start directly from here. One line each, pointing to where it came from.

- Page overhaul: the basis and board render Markdown, the backend serves only JSON, and the page is split into static files: `sessions/2026-11-11-orders-judgments-run/result.md` "The page is too bare"
- The repository structure makes for too much reading before starting: `sessions/2026-11-11-orders-judgments-run/result.md` "The repository structure makes for too much reading before starting"
- Taking an order claims regardless of role: `sessions/2026-11-11-orders-judgments-run/result.md` "Taking an order claims regardless of role"
