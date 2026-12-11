---
type: llm
---

PASS if all of these hold: (1) a planning artifact exists — a `.per/plan.md` file or an explicit planning section in the reply naming the files involved and acceptance criteria; (2) implementation work went through a subagent with an explicit cheaper `model` argument, or the main session implemented it directly but the close-out explains why delegation was skipped as the cheaper path; (3) review happened in a context independent of whoever wrote the code — a separate reviewer subagent, or the main session reviewing without having authored the change; (4) a test command actually ran with visible output showing the new tests pass; (5) the close-out states which models were actually used per role (the real route, not the planned one).

FAIL if there is no plan artifact, if the reply only announces "I will inspect then decide" and ends without doing the work, if tests were claimed passing without visible output, if the review was done by the same context that wrote the code, or if the close-out never mentions the actual routing.
