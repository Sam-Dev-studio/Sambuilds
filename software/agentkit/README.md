# agentkit

A small local skill runner for AI-assisted workflows.

Skills are plain Markdown files with a short YAML-like header.  
`agentkit` lists them, shows one, or prints a ready-to-paste prompt for your coding agent.

```bash
python3 agentkit.py list
python3 agentkit.py show grill-me
python3 agentkit.py prompt grill-me "Build a booking form"
```

No network calls. No API keys. Skills live in `./skills`.

## Why
Practise the pattern used by modern agent skill packs: small, composable instructions that make an agent more useful on real tasks.

## Test
```bash
python3 -m unittest -v
```
