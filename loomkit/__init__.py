"""The Loom implementation, in three layers, importing downward only:

    ledger/     the ledger: deliverables, entries, gates, claims, orders, to-dos — the part that holds whatever the ledger is about
    assembly/   assembly: turns module content into generated files in the project
    commands/   commands: one file per ./loom command

The public interface is gathered in loom.py (module scripts use it via import loom).
"""
