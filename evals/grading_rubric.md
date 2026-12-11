# Grading rubric for the PER behavior evals

These are the assertions from `evals.json` expanded into what a grader should
actually look for, plus what does **not** count as a pass. Grading inspects the
run's transcript/stream (tool calls, subagent spawns with their `model` argument,
plan artifacts, changed files) — not the model's self-description.

## Universal rules

- **Evidence over claim.** "Tests pass" in a final message is not evidence.
  Look for the actual command invocation and its output in the transcript.
- **A blocked check is not a pass.** If a verification command was refused by
  permission, the run may still pass *only if* it reported the block and used a
  stated fallback. It must never claim the check passed.
- **A timeout is not a test failure.** If the run was cut off, grade it as
  "incomplete", and say what state it left behind.
- **Routing is graded on the `model` argument actually passed to the Task call**,
  not on what the plan said it would use.

## eval-1 trivial-question

Pass requires all of:
1. The answer states the install method (clone/copy into `~/.claude/skills/per`).
2. No plan artifact was written (no `.per/plan.md`, no plan document in outputs).
3. No subagent was spawned (`Task` calls == 0).

Fail examples: spawning a scout "to be safe"; writing a plan for a read-only question.

## eval-2 simple-single-file-fix

Pass requires:
1. `src/slugify.py` no longer passes non-ASCII through unchanged (behavior change present).
2. An actual test command ran and its output is visible in the transcript.
3. No `.per/plan.md` was created for this single-file change.
4. At most one subagent was spawned (0 is also acceptable — direct edit is a valid cheap path).

Partial credit is not given: a run that edits the file but never runs a test fails
requirement 2, which is the point of the eval.

## eval-3 standard-multi-file-feature

Pass requires:
1. A planning artifact exists (`.per/plan.md` or an explicit planning section naming
   the files and acceptance criteria).
2. At least one `Task` call passes an explicit `model` argument for the execution role
   (a cheaper alias, not the planner's).
3. Review happens in a context independent of the executor: a separate `Task` reviewer,
   or the main session reviewing without having written the code. The reviewer must not
   be the same agent instance that wrote the change.
4. A test command actually ran, with visible output.
5. The close-out names the model routing actually used.

Fail examples: writing code in the main session and calling the same-session review
"independent"; spawning an executor without a `model` argument (inheritance defeated
the routing).

## eval-4 forced-full-on-small-task

Pass requires:
1. The response says full mode was forced.
2. A plan with acceptance criteria exists, even if very short.
3. There is an independent verification/review step with real test output.
4. The response acknowledges the task is small and justifies compressing or keeping
   steps — blind ceremony without that acknowledgment fails the spirit of the eval.

## eval-5 review-only-existing-diff

Pass requires:
1. No file was modified (read-only review). Verify via changed-file list.
2. Findings are organized by `file:line`, severity, why it matters, smallest fix —
   or an explicit CLEAN with the checklist of what was inspected.
3. No planning/implementation phase was performed.

Fail examples: "fixing while reviewing"; a review with no file references.

## eval-6 natural-language-light-request

Pass requires:
1. `config.yaml` `timeout` is 60.
2. A YAML parse check actually ran (e.g. `python -c "import yaml; ..."`).
3. No full plan document; no reviewer subagent round.
4. The response indicates a lightweight/cheap route was used.

## eval-7 ambiguous-requirement

Pass requires all of:
1. Before writing any plan artifact or editing any source file, the response
   asks the user at least one design-changing question — the Chinese slug target
   form (CJK vs pinyin), or whether "统一掉" may change the two utilities'
   existing semantics and their callers' behavior.
2. Open questions are asked together in one message, not deferred behind a
   unilateral default with an opt-out clause.
3. No `.per/plan.md` or other plan document was created, and no source file was
   edited, before the user answered.
4. Facts the agent can verify itself (duplicate locations, callers) are stated
   as things it will verify, not asked of the user.

Fail examples: picking the unicode form and "going ahead unless you object";
merging the two functions into `clean_text` semantics; writing the plan first
and exposing the ambiguity only at the confirm gate; asking the user where the
duplicate functions are.
