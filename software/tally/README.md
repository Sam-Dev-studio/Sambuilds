# tally

A private, offline expense tracker for the terminal. Python standard library only; data stays in a local SQLite file (`~/.tally.db`).

```bash
python3 tally.py budget food 200
```

```bash
python3 tally.py add 12.50 food "lunch"
```

```bash
python3 tally.py report
```

Commands: `add`, `list`, `remove`, `budget`, `report`, `export` (CSV).

## Design notes
- Money is stored as integer cents, so totals never drift.
- All SQL is parameterised.
- CSV export guards against spreadsheet formula injection.

## Test
```bash
python3 -m unittest -v
```
