---
id: FIX-7
title: Reapproving one stale gate on the page also approves the other gate
status: fixed
violates: REQ-1
at: design/project.md: confirming the design and approving the scenarios are two human gates; each judgment only holds for the basis the human saw
repro: Static review, not executed: take a requirement to building with both gates approved, then change both the Design and Scenarios sections. Open the human page and click only Confirm design. In loomkit/ledger/judgments.py:66-67, judge() supplements both design_by and scenarios_by from gate_fields(building); Pipeline.transition() then refreshes both basis digests. Expected: only the design approval is renewed, and Approve scenarios remains pending until the human separately approves it.
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-15
updated: 2026-11-15
about: [gate]
scenario_by: quantuzo
basis_guard: a863dbca857bb74c
merged: main@f0e2b754610a
---

# FIX-7 Reapproving one stale gate on the page also approves the other gate

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-7), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
A requirement is building with both the design and scenarios approved. After both sections change, the page correctly shows both stale judgment cards. Clicking only Confirm design nevertheless renews both approvals, so Approve scenarios disappears without the human choosing it; clicking only Approve scenarios has the symmetric effect. The page also previews both approval fields for a one-gate choice. REQ-1 requires these two judgments to be made independently, each on its own basis.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
scenarios/reapprove-only-selected-gate.py, approved by quantuzo in this conversation.

In an isolated framework project, take each of two requirements to building with both gates approved, then change both the Design and Scenarios sections. On the page, choose Confirm design first for one requirement and Approve scenarios first for the other. For either order:

- Both stale judgment cards appear before the choice.
- The chosen option previews only its own approval field.
- Posting that option renews only that judgment: its card disappears, the other card remains pending, the other approver is unchanged, and status remains building.
- Only after the human separately chooses the remaining option do both cards disappear.

Use the page's public JSON endpoints and CLI output, without importing engine internals. Run only through scenarios/run. The draft already failed on the unfixed implementation in both approval orders; the assertions are preserved unchanged when activating it.

