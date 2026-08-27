---
name: code-review-checklist
description: Use when reviewing a pull request to ensure consistent coverage of correctness, tests, security, performance and style before approving.
---

# Code Review Checklist (v1.1)

1. **Correctness** — does the change do what the PR description claims?
2. **Tests** — are new or changed behaviors covered by tests?
3. **Security** — check for injection, secrets committed in code, unsafe deserialization.
4. **Performance** — look for obvious N+1 queries, unbounded loops or unnecessary allocations.
5. **Readability** — clear naming, no dead code, comments only where needed.
6. **Scope** — the diff matches the stated intent, no unrelated changes.

Leave actionable comments; approve only when all points are satisfied.
