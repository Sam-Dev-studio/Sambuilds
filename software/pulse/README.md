# pulse

A tiny terminal systems pulse: CPU, memory, and uptime at a glance.
Python standard library only.

```bash
python3 pulse.py
python3 pulse.py --watch
python3 pulse.py --json
```

## What it shows
- Load average
- Memory used / total
- Uptime
- Process count

Built to practise reading `/proc` (Linux) with clean fallbacks elsewhere.

## Test
```bash
python3 -m unittest -v
```
