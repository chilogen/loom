# Example: one full loop

A fictional "dash parry" feature goes through all three loops. For humans to understand the flow, and for Agents as a format reference.

```
THREAD-0001 ─finalization gate→ TASK-0001..0003 → thread closed into main → BUILD-0001 (tester-a playtests) ─triage gate─┬─ FB-1 (feel) → THREAD-0002
                                                                                       └─ FB-2 (bug) → TASK-0004
```

Details worth noting:
- How the human's own words in a thread's **tuning log** become the defaults of **Spec · Tunable parameters** and the anchors of **Experience goals** in the same document.
- **The open question "hit while dashing"** shows how to ask a human when production runs into ambiguity, and how the answer is written back into the spec and the log.
- FB-1 wasn't routed to "change the window value"; a new thread THREAD-0002 was opened instead — protecting the validated feel.
- FB-2, as a bug, became task TASK-0004 directly; it comes from main and goes back to main, without reopening the closed thread THREAD-0001.

```bash
./loom --root .loom/core/examples check
./loom --root .loom/core/examples show THREAD-0001
./loom --root .loom/core/examples next
```
