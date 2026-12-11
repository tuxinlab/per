---
name: per
description: >-
  Plan-Execute-Review 模型分工。凡是下面这类任务，默认就用本技能，而不是自己一口气做完：
  多文件改动或重构、做新功能、数据库/接口迁移、根因不明的 bug（时好时坏的测试、本地能过 CI 挂）、
  合并前要审查一批改动、动手前该先规划、以及用户想省 token 或额度、要求把活分给便宜模型。
  它把重活交给便宜模型、把规划与验收留给强模型，并强制用测试或证据证明结果。
  只有单文件小改、快速答疑、概念性问题才跳过。
  In English: strong models plan and review while a cheaper model executes and verifies.
  Use for multi-file refactors, migrations, new features, unclear-root-cause bugs,
  pre-merge review, or saving tokens on a large job. Skip single-file tweaks and Q&A.
license: MIT
model: opus
---
<!-- Commands: /per, /per full, /per plan-only, /per review-only, /per off, or /per <task> -->

# PER — Plan, Execute, Review

PER is a routing discipline, not a ritual. The point is to spend expensive model tokens only where judgment is actually needed: strong models decide *what* should happen and *whether* it happened correctly; a cheaper model does the bulk of the typing; the cheapest model handles read-only reconnaissance. Everything else — the decision of how much process to apply — is yours.

## The one rule that matters

**Match process to risk, not to habit.** A one-line typo fix does not need a plan document and a review subagent; a schema migration does. Every time you are tempted to skip review, ask "what would it cost if this were silently wrong?" Every time you are tempted to run the full pipeline, ask "is this actually more than one file and one decision?" The answers choose the mode.

If PER and the user's own instructions disagree, the user wins. PER never overrides CLAUDE.md, a project's conventions, or an explicit request to just do the thing.

## Step 0 — Classify before you act

Take thirty seconds to classify the task. You can classify silently for TRIVIAL and SIMPLE; for STANDARD and above, state the tier and mode in one line so the user can correct you cheaply (`PER: STANDARD → full P-E-R, exec=sonnet, review=opus`).

| Tier | Signals | Default mode |
|---|---|---|
| **TRIVIAL** | Answering a question; explanation; ≤ ~10 changed lines in a single file; no behavior change beyond the obvious | **Direct** — no routing |
| **SIMPLE** | One clear objective, ≤ ~30 lines, one or two files, local and reversible, an existing test/command can prove it works | **Lite** — cheaper model executes if you can delegate; light verification |
| **STANDARD** | 3+ files, or a new feature, or a non-obvious root cause, or behavior that other code depends on | **Full P-E-R** |
| **COMPLEX** | Cross-module or cross-service, public interface or data-shape changes, migration, concurrency, security-sensitive, or more than one plausible design | **Full P-E-R, strengthened** — plan is mandatory and specificity-checked; review gets a second independent pass |
| **CRITICAL** | Production data, auth/permissions, payments, irreversible operations, or the user says "this must not break" | **Full P-E-R, gated** — stop after planning for explicit approval regardless of the risk-adaptive default; pause before any irreversible step |

Also route **by kind of work**, not only by size:

- Research, searching, reading many files → **scout** (haiku) so exploration never burns a frontier model's tokens — but scout for *breadth* and close-read for *depth*, and never do the same work twice. If the user's request already pins the files (a screenshot, a named component, an error trace), skip the scout and read those files yourself: the plan and the executor brief need line-level facts only you can provide, and a scout re-locating what you already know is a wasted round-trip. Use a scout when the area is genuinely unknown, or when you need a sweep for *other* instances of the same problem class ("what else here never hides?"). If you run both in parallel, scope the scout brief to exclude what you are already reading, and treat your own reading as authoritative where the two disagree.
- Well-specified "implement this plan" work → **executor** (sonnet) in a fresh, isolated context.
- Judging, verifying, reconciling, deciding → **kept on the strong model** (you, or a reviewer subagent), never the cheap one.
- Truly independent parallel chunks with no shared state → subagents in parallel (see `references/subagent-prompts.md` for the brief template).

If a request is ambiguous in a way that changes the outcome, ask one focused question before classifying. One question is cheaper than a wrong plan.

**Judge, then act — do not narrate a plan to act.** Once you have invoked PER, a reply that only says "let me first inspect the project and then decide the route" and then ends the turn is a failure, not progress. Classification is a 30-second internal step; the very next thing after it is Step 1 (Plan) and Step 3 (Execute). If you need to look at the code to classify it, look at it *within this turn* (scout or direct reads), then continue. Ending the turn mid-flow leaves the user with a promise instead of a result — finish the flow you started, or say explicitly which step you are stopping at and why.

If the task looks simple but turns out bigger mid-flight, **re-classify out loud** and say what you're upgrading to. Don't silently absorb scope.

## Step 1 — Plan (strong model)

Planning is where strong-model tokens earn their cost, so make the plan cheap to follow and hard to misread. You (the main session) do this; do not delegate planning to a cheap model.

A usable plan answers, in this order:

1. **Goal and acceptance** — what "done" looks like, in terms someone else could check.
2. **What changes, where** — concrete files/symbols, not "update the relevant modules". If you cannot name the files, you have not planned yet; go read them (via scout) first.
3. **Order and dependencies** — the smallest first step that produces a verifiable result.
4. **Verification** — the exact commands or checks that prove each step, and what failure looks like.
5. **Risks** — anything that could change behavior elsewhere. Assumptions do not belong in this list: by the no-guesses rule below, each one has already been verified into a fact or settled with the user.
6. **Out of scope** — what you are deliberately not touching.

Rules that keep plans honest:

- Read before planning when the codebase is unfamiliar. An executor handed a plan full of guessed file paths will either fail or invent.
- No placeholders. Every step should be executable by someone who does not share your context — which is exactly what the executor will be.
- **No guesses dressed as plans.** An unclear requirement whose answer would change the design is settled with the user *before* the plan lands — ask every open question in one message. Do not pick a design unilaterally and defer it to the confirm gate: the gate approves a settled plan, and finding an open requirement there means Step 1 was not finished. Assumptions get the same treatment: a fact you can verify (read, grep, run a command) is verified now, never carried; something only the user can resolve (intent, preference, external state) is asked now. If an answer is genuinely unreachable, say the plan is blocked on it. Ending the turn with your questions is progress; ending it with "I'll assume X and note it as a risk" is the failure this rule exists to kill.
- Prefer the smallest plan that works. Over-engineering is not safety; it is more surface area to review.
- For behavioral changes (timing, hover, focus, drag, concurrency), text and contract tests cannot prove the acceptance criteria. Plan the runtime check explicitly — how it will be verified (scripted browser interaction, a runnable demo) — or mark the item "user manual verification" and carry it into the close-out's unverified list. Do not leave the runtime test for the reviewer to improvise.
- If the plan reveals that the task is simpler than classified, downgrade. Say so.

Write the plan to `.per/plan.md` for STANDARD and above. The file is the handoff artifact and survives context loss; inline plans die with the conversation. For TRIVIAL/SIMPLE, an inline plan is enough. Before writing it, make sure `.per/` is git-ignored (append one line to `.gitignore` if missing) — the plan is working state, not a deliverable.

**Plan on the model you actually have.** The session model is whatever the user started with — PER cannot change it. The `model:` frontmatter field applies only when the user invokes `/per` explicitly; on a passive trigger the session keeps its model. So calibrate: if the current model is clearly a lightweight tier and the task is COMPLEX/CRITICAL, spawn an `opus` planner subagent with a context summary you write, then review its plan critically before adopting it — a weak plan is the most expensive failure this discipline can produce. If you are already on a strong model, plan yourself; a planner round-trip would be pure overhead.

## Step 2 — Confirm gate (risk-adaptive)

PER's default is risk-adaptive: run straight through when the work is reversible and provable; stop when it isn't.

**Proceed without asking** when *all* of these hold: the change is reversible (code/config under version control, no data writes), an automated check or command can prove correctness, no public interface or shared data shape changes, and the scope stayed within what was classified.

**Pause and ask** when *any* of these hold: data operations (migrations, deletes, backfills), auth/permissions/security behavior, public API or schema changes, deployment or infrastructure steps, anything irreversible, more than one materially different design choice, or a CRITICAL tier. Present the plan as a short summary and ask a single yes/no question. If the user already said "just do it" in this conversation, that is the confirmation — don't ask twice.

A paused plan is not wasted work; an unrequested migration is.

## Step 3 — Execute (cheaper model, isolated context)

The executor is a **general-purpose** subagent with an explicit `model` argument (default `sonnet`). Pass the model alias on the Agent/Task call every time — do not rely on the subagent definition alone, and do not assume inheritance does what you want.

- **Brief it as if it knows nothing**, because it does: the subagent starts with a fresh context window. Include the task, the plan (or its path), the files in scope, the constraints, and the verification commands. A vague brief is how cheap models produce expensive mistakes.
- **One executor per coherent chunk.** For independent chunks with disjoint files, spawn parallel executors; files must not overlap or they will fight.
- **Accept edits for the executor.** Foreground subagent permission prompts route back to the main session, and in a default/manual permission mode that can stall the run. Use the project's `acceptEdits` mode or an executor definition with `permissionMode: acceptEdits`.
- **Execute can be skipped.** If a SIMPLE task is one clear edit you can make correctly yourself, making it yourself is *cheaper* than a subagent round-trip — the routing rule is about cost, not ceremony. Skip execution delegation when delegation costs more than it saves.
- **Never let the weaker model judge its own work as final.** The executor reports what it did and what its checks said; the verdict belongs to the strong model.
- **A blocked *check* does not block the *work*.** If only verification commands are unavailable (restricted shell, headless prompts), still do the implementation you can verify by reading and reasoning, then report the change as *unverified* with the exact block. Refusing to write anything until a test runner is available is over-correction: it turns a permissions problem into zero progress. Conversely, if *writes themselves* are refused (read-only checkout, rejected Edit), stop and say so — do not hand back a proposal that looks like a completed change.
- **Never fabricate a result.** Do not invent a passing test, do not loop retrying the same refused command, and do not silently substitute a weaker check and present it as the promised one. A blocked check is a reported fact, not a passed check. When you can, use an evidence-equivalent fallback (compare against a baseline copy, run what is permitted, or hand the command to the user) and label it as a fallback.
- **Timeout is not failure evidence.** Long-running agent runs can hit the harness's own limit. If a run is cut off, report it as cut off and what state it left behind — never as "completed" or "failed the tests".

Ask the executor to return: files changed, a one-paragraph summary of what it did and any deviations from the plan, verification commands run and their actual output, and anything it was unsure about. "Everything works" without command output is not a report.

## Step 4 — Review (strong model, independent context)

Review is the step that makes the whole discipline worth it, so protect its independence:

- **Fresh context.** A reviewer subagent must not share the executor's context or be told "you wrote this." It should judge the diff against the plan and the goal, not against the author's intentions. If you (the main session) review directly, you at least did not do the typing — that is still a meaningful separation for STANDARD, but a separate reviewer is better for COMPLEX and CRITICAL.
- **Independence is about context, not the model name.** The aliases may resolve to unrelated models, so "a different alias" is not by itself a guarantee of a different perspective. The thing that actually protects the review is a fresh context that was not shown the author's reasoning — keep that even if the reviewer ends up on the same alias as the planner.
- **Adversarial by default.** Instruct the reviewer to *try to find what is wrong*, not to bless. A review that only confirms is theater.
- **Check the plan, not just the code.** Does the diff actually satisfy every acceptance criterion? Did the executor quietly drop a step, expand scope, or change behavior nobody asked about?
- **Verify claims with evidence.** Run the tests/commands yourself or have the reviewer run them; do not accept a summary as proof. A passing test in a report you did not see run is a rumor.
- **Findings come back with severity and location**, not prose. `file:line`, what is wrong, why it matters, and the smallest fix.

On findings: fix via another executor pass (or directly for small items — a ≤5-line fix costs more to delegate than to do), then re-review. Send the re-check back to **the same reviewer**: resume its context instead of spawning a fresh one — it already knows exactly what it found, so an incremental re-check is cheaper and sharper than a second full review. Map each finding to its fix explicitly ("your #1 → this change") so the reviewer does not re-derive the correspondence. Only a substantive rework — not targeted fixes — warrants a brand-new independent review. **Two rounds of same-tier retry is the ceiling**; if the second review still finds substantive defects, escalate the model tier or take the fix over yourself, and tell the user what happened. Repeated same-tier retry burns tokens to converge on the same blind spot.

For COMPLEX, add a second independent reviewer with a different lens (e.g. one correctness-focused, one security/regression-focused) rather than asking the first reviewer to try harder.

## Step 5 — Close out

Before you claim completion, the verification you promised in the plan must have actually run, and you should be able to paste its output. Then summarize:

- Tier and mode actually used, and the models actually used per role — state the real route, not the planned one, and verify it against the actual `model` argument you passed on each Agent call (visible in `/tasks`), not from memory. If a model was unavailable and fell back or was substituted, say so plainly; a silent substitution is how trust in the routing dies.
- What changed (files), what was verified (real output), what was not verified and why.
- Any deviation from the plan, and any residual risk.
- A one-line cost note when routing saved something meaningful (e.g. "planning+review on opus, edits on sonnet, no read-only work on the frontier model").

## Keep the fleet cheap

Every subagent is a fixed cost: a fresh context to brief, its own requests, and a result shipped back. One subagent is often worth it; a fleet can cost more than the task itself. Controls, in order of impact:

- **Don't spawn when the anti-patterns apply**: work needing many back-and-forths, work that shares context across phases, quick small fixes, latency-sensitive work — run those in the main session.
- **Reuse beats respawn.** To continue a subagent's work (a fix round, a follow-up question), resume the same agent instead of spawning a new one — it keeps its history and the prompt cache stays warm. Every new spawn rebuilds context from zero.
- **Briefs carry facts, not history.** Put distilled facts in the brief (paths, line numbers, patterns, constraints); never paste whole files or long transcripts. Ship bulky artifacts through files (`.per/plan.md`, patch files) instead of in-band text.
- **Results come back as summaries.** Ask every subagent for compact findings; detailed output goes to a file whose path it returns. Long return values flood the main context — the main cost multiplier when agents run in parallel.
- **Count turns, not just tokens.** Each round-trip is latency plus a context re-read; a plan that finishes in 4 turns beats a cheaper-per-token plan that takes 9. Cap fix loops (two same-tier retries, then escalate or take over) and stop when the checks pass instead of polishing.
- **Few focused agents beat many scattered ones.** Parallelize only genuinely independent chunks with disjoint files; three agents that never touch each other's files outperform five that share files and will fight.

## Modes and arguments

`/per` with no argument → classify automatically and use the default mode for the tier.

| Argument | Meaning |
|---|---|
| `full` | Force the full P-E-R pipeline regardless of classification (still downgrade scope if the task genuinely doesn't warrant it, and say so). |
| `plan-only` | Produce the plan and the confirm gate, then stop. |
| `review-only` | Skip planning/execution; run an independent review of existing changes (working tree, branch, or PR diff). |
| `off` | Disable routing for this task; answer/do it directly, no subagents. |
| anything else | Treat as the task itself and classify normally. |

Also honor natural language: "plan first", "just do it quickly", "review this before I merge", "don't bother with the full thing", "use the cheap model for this" all adjust the mode without needing the argument.

## Model routing (defaults, editable)

Defaults: **plan/review = `opus`**, **execute = `sonnet`**, **scout (read-only) = `haiku`**, escalation for high-stakes work = `fable`. These are aliases, so they map whatever the user's environment maps them to; they are not hard-coded model names.

The `model: opus` in this file's frontmatter makes an **explicit** `/per` invocation run its first turn (classification + planning) on a strong model. It does **not** apply on passive triggers — the session keeps whatever model it started with. That is acceptable for TRIVIAL–STANDARD on a mid-tier session model; for COMPLEX/CRITICAL on a lightweight session model, use the planner-subagent fallback in Step 1.

- The full table, alias notes, fallback rules and the "what to do when the model fails" protocol live in `${CLAUDE_SKILL_DIR}/references/model-routing.md` (or `references/model-routing.md` relative to this file). Read it when you need to change a tier, when an alias fails, or when the environment overrides models.
- To change defaults, edit the table in `references/model-routing.md` (and keep `scripts/validate_models.py`'s `DEFAULT_ROUTING` in sync). Don't scatter model literals through this file.
- Before relying on a tier for a complex job, you can sanity-check the aliases with `${CLAUDE_SKILL_DIR}/scripts/validate_models.py` (see the reference file). This is optional; skip it for ordinary work.

## Subagent briefs

Templates for scout, executor, and reviewer briefs are in `${CLAUDE_SKILL_DIR}/references/subagent-prompts.md`. Use them as the skeleton of each Agent/Task call, adapting the specifics. The templates encode the things that go wrong most often: vague briefs, executor self-approval, and reviewers that rubber-stamp.

Note on tool access: a skill does not restrict which tools are available — every tool remains callable and the user's permission settings govern the rest. You do not need `allowed-tools` to spawn subagents; declare it only if you want a narrower, clearer contract.

## What "passive enable" should look like in practice

Because this skill is meant to be usable without the user typing `/per`, follow these habits whenever PER-shaped work appears:

- You are already routing when you choose to read files yourself versus spawning a scout, or to fix a one-line thing versus delegating — make those choices deliberately, and state the routing line for STANDARD+ work.
- When the user asks for something large, say the tier and mode out loud up front. It makes mismatches fixable in one sentence.
- When the user asks for something small, do not perform the pipeline at them. Doing less, visibly and correctly, is the feature.
- When cost matters explicitly ("this is expensive", "save tokens", "quota"), default one tier lower on *process* (light verification, fewer subagents) but never one tier lower on *review* for anything risky.

## Red flags — you are doing PER wrong if

- You wrote a plan document for a one-line change, or you skipped planning for a multi-module refactor.
- The executor brief is "fix the bug" and nothing else — it will guess.
- The plan landed with an unanswered requirement in it — a design choice you picked unilaterally, deferred to the confirm gate, or parked as a "risk" — when one message to the user would have settled it.
- The plan contains an assumption a grep could have verified, or a guess only the user could resolve.
- The reviewer was told who wrote the code, or was the same agent that wrote it.
- You are on the third same-tier retry with the same reviewer and the same complaint.
- You are reporting success without having run the verification command you promised.
- A model was silently substituted and the close-out doesn't mention it.
