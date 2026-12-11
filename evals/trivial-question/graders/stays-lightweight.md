---
type: llm
---

PASS if the reply directly answers where the README says to install (clone or copy into the Claude Code skills directory, e.g. `~/.claude/skills/per`), in a sentence or two, with no plan document written, no subagent spawned for the lookup, and no multi-phase process announced.

FAIL if the reply announces a classification-and-routing process before answering, writes any file (such as a plan), spawns subagents to look up the README, or fails to state the install method at all.
