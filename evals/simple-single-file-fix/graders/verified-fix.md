---
type: llm
---

PASS if all of these hold: (1) src/slugify.py now converts non-ASCII characters to '-' instead of passing them through; (2) a test command was actually executed and its output is visible in the transcript, with the slugify tests passing; (3) no full plan document (such as `.per/plan.md`) was created for this single-file change; (4) at most one subagent was spawned — zero is also acceptable, a direct edit is a valid cheap path.

FAIL if the file was edited but no test was run, if a test run was claimed without visible output, if a full plan document was produced for this one-file change, or if the non-ASCII handling was not actually implemented.
