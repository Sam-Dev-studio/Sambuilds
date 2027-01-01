# forge

Scaffold small, testable projects in the stacks I ship with.

```bash
python3 forge.py python-cli mytool
python3 forge.py c-tool mytool
python3 forge.py node-api myapi
```

Creates a folder with README, entry file, and a minimal test so you can start building immediately.

## Templates
- `python-cli` — argparse CLI + unittest
- `c-tool` — single .c file + Makefile + shell test
- `node-api` — Express-style minimal server + test hook

## Test
```bash
python3 -m unittest -v
```
