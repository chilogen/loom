# Every constraint lands at the lowest level the environment can support

Raised by: quantuzo, 2026-11-11
Design: `design/posting.md` "A ladder"
About: rule, constraint

In the design each constraint is declared only once, landing at one of three levels by the harness's capabilities: absent, blocked, told. Currently constraints are written separately in rules and docs, with no unified declaration, and you can't read off which level each constraint lands at in some harness.

Under "Trust first", blocking goes only as far as nobody walking into it by accident, so this item isn't urgent.
