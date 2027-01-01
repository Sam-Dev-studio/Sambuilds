---
name: ship-check
description: Pre-ship checklist for small tools and web features
---

Run this before calling a feature done:

1. Does it run with a single clear command?
2. Are the happy path and one failure path covered by a test or manual check?
3. Is user-facing text accurate and free of placeholders?
4. Are secrets / tokens out of the repo?
5. Is the README updated with run + test instructions?

Report a short PASS / FAIL list. Fix fails before shipping.
