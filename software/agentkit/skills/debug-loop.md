---
name: debug-loop
description: Structured loop for finding and fixing a bug without thrashing
---

When debugging:

1. Restate the failing behavior in one sentence.
2. Write the smallest reproduction (command or test).
3. Form one hypothesis at a time.
4. Change one thing, re-run the reproduction.
5. Keep a short log: hypothesis → result.
6. Stop and summarize when the test passes or after 5 failed hypotheses.

Never apply broad refactors while hunting a single bug.
