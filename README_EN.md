English | [简体中文](README.md)

# PER — Plan · Execute · Review

**Spend your strongest model only where it matters: a strong model plans and reviews, a mid-tier model executes, and the cheapest model does read-only reconnaissance.**

PER is a Claude Code skill, invoked as `/per`. It adds no automation wrapper and never switches your session model — it is a **routing discipline tiered by task risk**: complex tasks go through the full Plan → Execute → Review cycle, simple tasks are done directly, and ambiguous ones get a clarifying question first.

> Design premise: models differ in capability and price, so "who does what" should be decided by "how expensive it is when this goes wrong," not by a single fixed model doing everything. Note that the aliases (`fable`/`opus`/`sonnet`/`haiku`) are just labels — in some environments they even map to models from different vendors, so don't treat "tier" as a capability guarantee (see the FAQ below).

---

## The Problem It Solves

Using the strongest model for everything is the most reliable but also the most expensive; using a mid-tier model for everything is cheap but planning and review get sacrificed. The reality:

- **Planning** wrong means everything after it is wasted → worth a strong model.
- **Review** missed means bugs slip into production silently → worth a strong model.
- **Executing** is writing code against an already-verified plan, and it's the bulk of token usage → a mid-tier model is enough.
- **Reading files, searching, grep** is pure grunt work → the cheapest model suffices.

PER writes this dividing line down and, at the start of every task, decides "how far up this ladder do we need to go this time."

---

## Installation

Any one of the three options below. In all cases the install target is `~/.claude/skills/per/` (the directory name is the invocation name, so the command is `/per`).

### Option 1: One-command install (recommended)

Git Bash / macOS / Linux:

```bash
git clone --depth 1 https://github.com/tuxinlab/per.git ~/.claude/skills/per
```

Windows PowerShell:

```powershell
git clone --depth 1 https://github.com/tuxinlab/per.git "$env:USERPROFILE\.claude\skills\per"
```

If the directory already exists, delete or rename it first. Use Option 3 if you don't have git.

### Option 2: Let Claude install it (prompt-based install)

Paste the whole block below into any Claude Code session:

```
Please install https://github.com/tuxinlab/per as a Claude Code skill:
1. If ~/.claude/skills/per already exists, rename it to per.bak-<timestamp> as a backup first;
2. git clone --depth 1 into ~/.claude/skills/per (if clone fails, download the zip with curl and extract it);
3. Verify SKILL.md exists and its frontmatter parses as YAML;
4. If a dist/ folder exists, delete it (the GitHub repo already excludes it via .gitignore, so a normal clone won't contain one; keep evals/ and tests/), then tell me how to use /per.
Don't touch any of my other configuration.
```

Good for when you'd rather not touch a terminal, or when network restrictions require a mirror. Worth glancing at the commands it will run before letting it proceed.

### Option 3: Manual install

1. Download the repo ZIP and extract it (or `git clone` it anywhere);
2. Put the extracted folder at `~/.claude/skills/per/`, making sure `SKILL.md` sits at the root of `per/`. Note that the GitHub ZIP extracts to a folder named `per-main` — rename it to `per`;
3. If a `dist/` folder exists, delete it (the GitHub repo already excludes it via `.gitignore`, so neither the ZIP nor a clone contains one).

Manual copy via PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills\per"
Copy-Item -Recurse .\* "$env:USERPROFILE\.claude\skills\per\" -Exclude "dist"
```

### Verify the install

Claude Code hot-reloads the skills directory, no restart needed; if the skill doesn't show up, run `/reload-skills`. Then verify either way:

- Type `/per` in a new session and see whether it's recognized;
- Or ask Claude: "List your currently available skills — is `per` among them?"

> You can also package it as a plugin for distribution — see [Distribution & Open Source](#distribution--open-source). Plugin commands get a prefix (e.g. `/per:per`); to keep plain `/per`, use one of the three options above.

---

## Usage

| Command | Behavior |
|---|---|
| `/per help me refactor the order module` | Auto-tiered; full P-E-R if complex |
| `/per full switch logging to structured output` | Force the full flow (even if it looks simple) |
| `/per plan-only migrate the database tables` | Plan + confirmation gate only; no code touched |
| `/per review-only` | Review current changes only; no planning or execution |
| `/per off what does this snippet do` | Routing off; answer directly |
| `/per help me look at this error` | Auto-judged SIMPLE or TRIVIAL; lightweight handling |

You can also skip the explicit call: when a task is clearly a non-trivial multi-file change, refactor, debugging session, or architecture work, the skill triggers on its own and is tiered by the same rules. Simple questions and small fixes are never forced through the full flow.

### Triage tiers (core)

| Tier | Typical signals | Default mode |
|---|---|---|
| **TRIVIAL** | Answering questions, explanations, single-file ≤10 lines, no behavior change | Do it directly, no routing |
| **SIMPLE** | Single goal, ≤30 lines, 1–2 files, reversible, verifiable with existing tests | Lightweight: cheap model executes + light acceptance check |
| **STANDARD** | 3+ files, new features, unknown root cause, behavior other code depends on | Full P-E-R |
| **COMPLEX** | Cross-module/service, public interface or data-structure changes, migrations, concurrency, security-sensitive | Full P-E-R + hardening (plan required, review adds an independent verification pass) |
| **CRITICAL** | Production data, auth/permissions, payments, irreversible operations, "must never break" | Full P-E-R + mandatory confirmation after planning |

Tiering is not hard-coded: `SKILL.md` spells out the signals and the model judges the actual situation. You can always override with a single word — `full` or `off`.

### Model defaults (editable)

| Role | Default | Notes |
|---|---|---|
| Planning (planner) | `opus` | Strong model decides what to do and where |
| Execution (executor) | `sonnet` | Implements to plan; the bulk of tokens |
| Reconnaissance (scout) | `haiku` | Read-only search/read; cheapest |
| Review (reviewer) | `opus` | Independent context, adversarial review |
| Escalation | `fable` | High-risk cases only |

To change them: edit the default table in `references/model-routing.md` (and keep `scripts/validate_models.py` in sync). Everything uses **aliases** (`sonnet`/`opus`/`haiku`/`fable`) that map to the actual models in your environment — no hard-coded version names.

---

## How It Runs

1. **Plan** (strong model, i.e. you): write out goals, acceptance criteria, the concrete files/symbols involved, execution order, verification commands, risks, and what's out of scope. STANDARD and above write it to `.per/plan.md`. Before a plan is finalized, two kinds of uncertainty must be driven to zero: ambiguous requirements whose answers would change the design get asked of the user once, in one batch; assumptions you can verify yourself (read the code, run commands) get verified on the spot — unilaterally settling design decisions is not allowed, and neither is parking guesses in the plan as "risks."
2. **Confirmation gate** (risk-adaptive): reversible with automated verification → proceed directly; involves data/security/public interfaces/irreversible ops/multiple design choices → pause for a one-line confirmation. The gate approves a **finalized plan**; requirement-level questions belong to the planning phase and shouldn't surface only at this point.
3. **Execute** (mid-tier subagent, fresh context): hand the subagent the plan and constraints as a complete brief, with an explicit `model`, and require it to return a change list + actual verification output + deviations.
4. **Review** (strong model, independent context): not told who wrote the code; verifies acceptance criteria first, then hunts for behavioral regressions and bugs; findings returned as `file:line + severity + minimal fix`.
5. **Wrap-up**: "done" may only be claimed after verification actually ran; report the model routing actually used (including any downgrades/substitutions), unverified items, and residual risks, honestly.

Rule details live in `SKILL.md`; subagent brief templates in `references/subagent-prompts.md`.

---

## Deliberate Design Trade-offs

- **No ceremony for small tasks.** Attaching a plan and review subagent to a one-line typo costs more than the task itself. The whole point of tiering is to avoid this ritual tax.
- **Execution can be skipped too.** When a SIMPLE task is one you'd nail in a single edit, doing it yourself is cheaper than dispatching a subagent — the routing rules follow cost, not form.
- **Review independence is non-negotiable.** The reviewer can't share context with the executor and shouldn't know who wrote the code; otherwise review turns into endorsement.
- **Same-tier retries are capped.** A third same-tier retry from the same reviewer with the same objection just burns tokens; after two failed rounds, escalate the model or take it over yourself, and say so honestly.
- **Report the routing actually used (including silent downgrades).** Model aliases can be silently swapped under restricted environments or org allowlists — hiding it hurts more than the downgrade itself.
- **Plans don't land on guesses.** Ambiguous requirements that would change the design get asked of the user first (one batched round); verifiable assumptions get verified on the spot, and if they can't be, the plan is honestly marked blocked — a plan landed on guesses is the most expensive failure mode in this discipline.
- **It never overrides your rules.** PER only orchestrates process; your CLAUDE.md, project conventions, and explicit instructions always win.

---

## Directory Structure

```
per/
├── SKILL.md                      # skill body (English): tiers, modes, five-step flow, red lines
├── README.md                     # Chinese README
├── README_EN.md                  # this file (English)
├── references/
│   ├── model-routing.md          # model default table, priorities, failure protocol, cost notes
│   └── subagent-prompts.md       # scout / executor / reviewer brief templates
├── scripts/
│   └── validate_models.py        # validates routing-table aliases, independence, FORCE env vars
├── tests/
│   └── test_validate_models.py   # normal/boundary/error cases
├── evals/
│   └── evals.json                # trigger & behavior eval cases
└── LICENSE
```

---

## Distribution & Open Source

**For users**: use any of the [three install options](#installation) above; the command is always `/per`.

**For maintainers**: the repo is directly distributable as-is (hand the whole directory over, or push it to GitHub for people to `git clone`) — no build step required. If you want the Claude Code plugin mechanism (supports one-line `/plugin marketplace add` installs and unified upgrades), you'll need to add `.claude-plugin/marketplace.json` and restructure to `skills/per/`, at the cost of prefixed commands like `/per:per`.

**Pre-release checks**:

```bash
python scripts/validate_models.py        # checks routing aliases and env-forced variables
python -m pytest tests/ -q               # 10 regression tests
```

> Note: the `model: opus` line in SKILL.md's frontmatter is an official Claude Code field (it runs the planning round on a strong model for explicit `/per` invocations), but skill-creator's `package_skill.py` packager only accepts the 6 base fields and errors out because of it. Temporarily delete that line when packaging a `.skill`; the Claude Code runtime is unaffected.

**Repackaging the `.skill`** (optional, distribution packages only): `package_skill.py` only excludes root-level `evals` and does **not** exclude `dist`, so pack from a clean copy that doesn't contain `dist/` — otherwise the new package nests the old one inside. On Windows you also need Python UTF-8 mode, or `quick_validate.py`'s `read_text()` decodes the Chinese description as GBK and fails:

```bash
PYTHONUTF8=1 PYTHONIOENCODING=utf-8 python -m scripts.package_skill <clean-copy>/PER <output-dir>
```

Temporarily delete the `model: opus` line from the copy's `SKILL.md` before packaging; the artifact lands as `PER.skill` in the output directory.

`evals/` and `tests/` don't participate in skill runtime — keep them in distributions (lets users verify) or drop them (smaller footprint). `dist/` is a packaging artifact; exclude it from distributions.

---

## FAQ

**Q: Is PER always cheaper?**
A: Not necessarily. Routing pays off by not using the strong model for mass execution/reading; but subagent round-trips have their own overhead. Routing a SIMPLE task through the full flow actually costs more — which is exactly why tiering and "execution can be skipped" exist.

**Q: Can it auto-switch my main session model?**
A: No. The skill frontmatter's `model` only affects that round; PER divides labor by passing an explicit `model` when dispatching subagents, and never changes your session settings.

**Q: Can the built-in Explore/Plan subagents do haiku scouting?**
A: Not guaranteed — built-in Explore/Plan follow the parent model. PER's scout uses `general-purpose` + `model: haiku`.

**Q: Does a misspelled model name fail immediately?**
A: No pre-validation; the error surfaces only on the first request. That's why PER requires explicit aliases, downgrades one tier on failure, and says so honestly.

**Q: Is a one-tier "downgrade" always worse?**
A: Not necessarily — it may be a completely different model. Aliases are just labels, and many environments map them to models from different vendors (for example, in some environments `opus` maps to deepseek, `sonnet` to deepseek-economy, `haiku` to glm, and `fable` to kimi). So "one tier down" is only a cost heuristic, **not a capability guarantee**; after any downgrade you must re-verify the output — never trust tier names.

**Q: Does review always need an independent subagent?**
A: STANDARD accepts review by you personally (you weren't the one writing the code, after all); COMPLEX / CRITICAL require an independent review subagent, and where needed a second reviewer with a different perspective.

**Q: What if a verification command gets blocked by permissions?**
A: Report the block honestly — don't fake a pass, and don't retry the same command in a loop. Substitute equivalent evidence: diff against a baseline copy, run checks that are allowed, or hand the command to the user to run. A permission block is a fact of "unverified," not "passed."

**Q: After installing a strong-triggering plugin like superpowers, passive triggers always pick another skill?**
A: Expected behavior. superpowers injects session-level rules via a SessionStart hook ("check for skills before any task"), and its sub-skills use MUST phrasing to precisely cover the "new feature / code change / bug fix" scenarios. Description-level skills can't out-compete hook-level mandates — it's a mechanism-level difference, not a PER bug. Recommended: invoke `/per` explicitly for coding tasks (100% reliable); or disable the strong-trigger plugin (`claude plugin disable superpowers@claude-plugins-official`, reversible anytime) and let PER own passive triggering. The two can also coexist — superpowers owns process methodology, PER owns model division of labor and verification.

**Q: Does a timeout count as failure?**
A: No. A timeout only means that run was truncated; you must report "truncated" along with the state it leaves behind — never rewrite it as "complete" or "test failure."

---

## Feedback & Contributing

Issues and improvement suggestions are welcome — open one at [Issues](https://github.com/tuxinlab/per/issues). Before sending a PR, run the pre-release checks (`validate_models.py` + `pytest`), and keep both READMEs and `references/` in sync when you change SKILL.md behavior.

---

## License

MIT — see [LICENSE](LICENSE).
