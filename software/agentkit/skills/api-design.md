---
name: api-design
description: Shape a small HTTP API before writing handlers
---

Before implementing endpoints:

1. List resources and the operations on each.
2. Choose status codes for success and the top 3 failures.
3. Define request/response JSON shapes with required fields only.
4. Decide auth boundary (none / session / token) and state it explicitly.
5. Write 3 example curls that prove the happy path.

Then implement the minimum to pass those curls.
