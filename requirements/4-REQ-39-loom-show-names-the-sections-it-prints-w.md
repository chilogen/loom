---
id: REQ-39
title: ./loom show names the sections it prints; without names it shows only the overview
status: wanted
priority:
about: [ledger, order]
owner:
design_by:
scenarios_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# REQ-39 ./loom show names the sections it prints; without names it shows only the overview

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Today `./loom show <ID>` prints the whole document: the ledger copy, then the work record, then module context and the Chains. An Agent that needs one section copies the whole output, cuts a piece out itself and writes it back; the cut can run past the section's end and carry other sections with it (FIX-22: REQ-35's Scenarios section was written back with the work record attached). Nothing actually needs the full text.

Wanted: `./loom show <ID>` alone answers "what is this and where does it stand" — its front matter (status, owner, who judged, …), the list of its sections and its chains — with no body text. To read content you name the sections, one or several in one call, and each comes back clearly marked with which section it is and whether it is in the ledger or the work record. The whole-document output is gone, with no compatibility path.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->
- [ ] Q-1 What does taking an order (./loom order <ID> --as <role>) hand over as context: (a) the overview, the same as ./loom show <ID>, plus the module context part's name if there is one — the taker names the sections it needs next; or (b) the whole ledger document plus module context, as today. Recommendation: (a). The order's context today is the same whole-document copy that show is retiring, and the same copy-and-cut follows from it; one way of seeing a deliverable, not two. Cost: approved scenario order-complete.py asserts the Wanted text is in the order's context and would be revised to read it with ./loom show REQ-3 want.

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

