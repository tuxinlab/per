# Model routing reference

All model identifiers used by PER are **aliases** (`sonnet`, `opus`, `haiku`, `fable`), not pinned model names. What each alias resolves to is controlled by the host environment (e.g. `ANTHROPIC_DEFAULT_OPUS_MODEL`, provider mappings, organization allowlists). PER therefore states a tier, not a literal model, and reports the alias it actually used.

## Default table

| Role | Default alias | Why | Change when |
|---|---|---|---|
| Planner | `opus` | Plans are where a strong model earns its cost: reading intent, naming files, choosing the smallest correct approach. | Use `fable` for CRITICAL architecture work; `opus` is usually enough. |
| Executor | `sonnet` | Implementation against a specific, verified plan is the highest-volume token spend; it does not need the strongest model. | Use `haiku` for mechanical, fully-specified edits with a hard check; `opus` when the "plan" is really a judgment call per file. |
| Scout (read-only) | `haiku` | Search/read/diff summaries are cheap work over large volumes; never spend frontier tokens on them. | Use `sonnet` when the exploration *requires* judgment (e.g. diagnosing behavior from many files). |
| Reviewer | `opus` | Review is judgment with real stakes; a weak reviewer that misses a defect costs more than it saves. | Use `fable` for CRITICAL/security review; `sonnet` only for SIMPLE diffs with hard automated checks. |
| Escalation | `fable` | Reserve for "a bug here is very expensive" moments. | — |

The edit point for defaults is this table. Keep `scripts/validate_models.py`'s `CANDIDATE_ALIASES` in sync if you rename things.

## Precedence (host-side, from Claude Code docs)

For a subagent spawned by the Agent tool, the model is resolved in this order:

1. the `model` parameter passed on that Agent/Task call,
2. the `model` field in the subagent's definition file,
3. the `CLAUDE_CODE_SUBAGENT_MODEL` environment variable,
4. the main conversation's model.

Consequences PER must respect:

- **Always pass the alias explicitly on the Agent call** for executor/reviewer/scout roles. Relying on the definition file alone is fragile; relying on inheritance is wrong (the child would get the main session's model, defeating the point).
- Some built-in agents (`Explore`, `Plan`) follow the parent model and are not suitable as "cheap scout" targets — spawn `general-purpose` with `model: haiku` for a cheap scout instead.
- The `model` in a SKILL.md frontmatter only affects the turn in which the skill runs; it does not permanently switch the session. PER does not attempt to change the main session model.
- If `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` is set, per-call overrides can be ignored — in that case report the actual routing rather than the intended one (see `validate_models.py`).

## Failure protocol

Aliases fail in ways that are easy to misread:

- A typo'd or unavailable alias is **not rejected up front**; the first request errors. Treat a subagent's immediate "there's an issue with the selected model" as a routing error, not a task error.
- Organization allowlists can cause a **silent fallback** to another model. If you asked for `fable` and the result came back from something else, say so in the close-out.
- If a role's alias is unusable: retry that role one tier **down** (planner `fable→opus`, reviewer `fable→opus`) and continue. Do not retry the same alias repeatedly. Downgrading the executor (`sonnet→haiku`) is only safe for mechanical work — verify the check still passes, or keep the work on the main model instead.
- If *no* alias can be resolved (e.g. a restricted environment), run the role in the main session and state that no routing occurred. Correctness beats routing.
- **Do not assume the aliases are related models.** In many environments the aliases map to different vendors entirely (e.g. this setup maps `opus`, `sonnet`, `haiku`, `fable` to four distinct model families). "One tier down" is therefore not a capability guarantee, only a cost heuristic — re-verify the output after any downgrade instead of trusting the tier name.

## Optional validation

`scripts/validate_models.py` is a convenience, not a gate:

```bash
python scripts/validate_models.py                 # check the configured aliases look resolvable
python scripts/validate_models.py --json          # machine-readable, for scripting
python scripts/validate_models.py --role executor # check one role
```

It cannot see the host's actual alias mapping (that lives in Claude Code's environment and may be provider-specific). Its job is to catch typos, unknown aliases, and definition-vs-skill mismatches, and to warn when the host forces a single subagent model. Run it only when routing matters or after editing defaults.

## Cost note — what routing buys

The savings of PER come from not spending frontier-model tokens on high-volume text (reading, searching, implementing an already-decided plan) while keeping frontier tokens on the two places where mistakes are expensive (planning and judging). It is entirely possible for PER to be *more expensive* than a direct edit on a SIMPLE task: a subagent round-trip has overhead. That is why the skill says to skip execution delegation when it costs more than it saves, and why the classification step exists at all.
