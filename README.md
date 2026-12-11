[English](README_EN.md) | 简体中文

# PER — Plan · Execute · Review

**让强模型只花在刀刃上：强模型规划与审查，一般模型执行，最便宜的模型做只读侦察。**

PER 是一个 Claude Code 技能（skill），命令是 `/per`。它不做任何自动化封装，也不切换你的会话模型——它是一套**按任务风险分级的路由纪律**：复杂任务走完整的「规划 → 执行 → 审查」，简单任务直做，模糊时先问一句。

> 设计前提：模型能力和价格不同，所以「谁来做」应当由「这件事错了多贵」决定，而不是由一个固定模型全包。注意别名（`fable`/`opus`/`sonnet`/`haiku`）只是标签——在某些环境里它们甚至映射到不同厂商的模型，不要把「档位高低」当成能力保证（见下文 FAQ）。

---

## 它解决什么问题

直接用最强模型做所有事，最稳但最贵；用一般模型做所有事，便宜但规划和审查会被牺牲。现实是：

- **规划**错了，后面全白干 → 这件事值得强模型。
- **审查**漏了，错误悄悄上线 → 这件事值得强模型。
- **执行**是照着已验证的计划写代码，是 token 大头 → 一般模型足够。
- **读文件、搜索、grep** 是纯体力活 → 最便宜的模型就够。

PER 就是把这条分界线写下来，并在每次任务开始时判断「这次需要走多远」。

---

## 安装

三种方式任选其一。安装目标都是 `~/.claude/skills/per/`（目录名即调用名，命令为 `/per`）。

### 方式一：一条命令安装（推荐）

Git Bash / macOS / Linux：

```bash
git clone --depth 1 https://github.com/tuxinlab/per.git ~/.claude/skills/per
```

Windows PowerShell：

```powershell
git clone --depth 1 https://github.com/tuxinlab/per.git "$env:USERPROFILE\.claude\skills\per"
```

若目录已存在，先删除或改名再执行。没有 git 时用方式三。

### 方式二：让 Claude 帮你装（提示词安装）

把下面整段复制给任意 Claude Code 会话：

```
请把 https://github.com/tuxinlab/per 安装为 Claude Code 技能：
1. 若 ~/.claude/skills/per 已存在，先改名备份为 per.bak-<时间戳>；
2. 用 git clone --depth 1 克隆到 ~/.claude/skills/per（失败则用 curl 下载 zip 并解压）；
3. 确认 SKILL.md 存在且 frontmatter 能被 YAML 解析；
4. 若目录里有 dist/ 则删除（GitHub 仓库已通过 .gitignore 排除它，正常克隆不含此目录；evals/ 与 tests/ 保留），最后告诉我 /per 该怎么用。
不要修改我的其他配置。
```

适合不想碰终端、或网络受限需要换镜像的情况。执行前值得看一眼它要跑的命令。

### 方式三：手动安装

1. 下载仓库 ZIP 并解压（或用 `git clone` 到任意位置）；
2. 把解压出的文件夹整体放到 `~/.claude/skills/per/`，确保 `SKILL.md` 就在 `per/` 根目录。注意 GitHub ZIP 解压出的文件夹名是 `per-main`，需重命名为 `per`；
3. 若目录里有 `dist/` 则删除（GitHub 上的仓库已通过 `.gitignore` 排除它，ZIP 与 clone 都不含）。

PowerShell 手动复制：

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills\per"
Copy-Item -Recurse .\* "$env:USERPROFILE\.claude\skills\per\" -Exclude "dist"
```

### 验证安装

Claude Code 会热加载技能目录，无需重启；若看不到技能，执行 `/reload-skills`。然后任选一种验证：

- 在新会话输入 `/per`，看是否被识别；
- 或问 Claude：「列出你当前可用的技能，其中有 per 吗？」

> 也可打包成 plugin 分发，详见 [分发与开源](#分发与开源)。plugin 方式命令会带前缀（如 `/per:per`），想保留 `/per` 请用上面三种方式。

---

## 使用

| 命令 | 行为 |
|---|---|
| `/per 帮我重构订单模块` | 自动分级，复杂则走完整 P-E-R |
| `/per full 把日志改成结构化输出` | 强制走完整流程（即使看起来简单） |
| `/per plan-only 迁移数据库表` | 只规划 + 确认门，不动代码 |
| `/per review-only` | 只审查当前改动，不规划不执行 |
| `/per off 这段是做什么的` | 关闭路由，直接回答 |
| `/per 帮我看看这个报错` | 自动判断为 SIMPLE 或 TRIVIAL，轻量处理 |

也可以不显式调用：当任务明显是非平凡的多文件改动、重构、调试、架构工作时，技能会被触发，并按同样规则分级。简单问题和小修不会被迫走完整流程。

### 分级表（核心）

| 等级 | 典型信号 | 默认模式 |
|---|---|---|
| **TRIVIAL** | 回答问题、解释、单文件 ≤10 行、行为无变化 | 直接做，不路由 |
| **SIMPLE** | 单一目标、≤30 行、1–2 文件、可逆、有现成测试可验证 | 轻量：便宜模型执行 + 轻验收 |
| **STANDARD** | 3+ 文件、新功能、根因不明、行为被其他代码依赖 | 完整 P-E-R |
| **COMPLEX** | 跨模块/服务、公共接口或数据结构变更、迁移、并发、安全敏感 | 完整 P-E-R + 强化（计划必写、审查加一轮独立校验） |
| **CRITICAL** | 生产数据、认证权限、支付、不可逆操作、"绝不能坏" | 完整 P-E-R + 计划后强制确认 |

分级不是硬编码：`SKILL.md` 里写明信号，模型会按实际情况判断，你始终可以一句 `full` / `off` 覆盖。

### 模型默认（可改）

| 角色 | 默认 | 说明 |
|---|---|---|
| 规划 planner | `opus` | 强模型决定做什么、在哪做 |
| 执行 executor | `sonnet` | 照计划实现，token 大头 |
| 侦察 scout | `haiku` | 只读搜索/读文件，最便宜 |
| 审查 reviewer | `opus` | 独立上下文、对抗式审查 |
| 升级 escalation | `fable` | 仅高风险时使用 |

改法：编辑 `references/model-routing.md` 的默认表（并同步 `scripts/validate_models.py`）。全部使用**别名**（`sonnet`/`opus`/`haiku`/`fable`），会映射到你环境里的实际模型，不写死版本号。

---

## 它是怎么执行的

1. **规划**（强模型，你本人）：写出目标、验收标准、具体涉及的文件/符号、执行顺序、验证命令、风险与不做什么。STANDARD 以上写入 `.per/plan.md`。计划落地前必须清零两类不确定：答案会改变设计的不明确需求，先一次性向用户问清；能自己查证的假设（读代码、跑命令）当场查证——不允许单方面拍板设计，也不允许把猜测写成"风险"留进计划。
2. **确认门**（风险自适应）：可逆且有自动化验证 → 直接继续；涉及数据/安全/公共接口/不可逆/多种设计选择 → 暂停，一句话确认。确认门是对**已定稿计划**的批准；需求级疑问属于规划阶段，不该留到这一步才暴露。
3. **执行**（一般模型子代理，全新上下文）：把计划和约束作为完整简报交给子代理，显式指定 `model`，要求返回改动清单 + 实际验证输出 + 偏离点。
4. **审查**（强模型，独立上下文）：不被告知作者是谁，先验证验收标准，再找行为回归与 bug；发现按 `file:line + 严重度 + 最小修复` 返回。
5. **收尾**：实际运行过验证才能说完成；如实报告实际用到的模型路由（含任何降级/替换）、未验证项与残余风险。

规则细节见 `SKILL.md`，子代理简报模板见 `references/subagent-prompts.md`。

---

## 一些刻意的设计取舍

- **小任务不做流程**。给一行 typo 配计划和审查子代理，成本高于任务本身。分级的存在就是为了避免这种「仪式感浪费」。
- **执行也可以跳过**。SIMPLE 且你本人一次就能改对时，直接改比派子代理更便宜——路由规则讲成本，不讲形式。
- **审查独立性不可省**。审查者不能和执行者同一上下文，也不应知道作者是谁；否则审查会变成背书。
- **同层重试有上限**。同一审查者、同一理由的第三次同层重试只会烧 token；两轮不过就升级模型或本人接手，并如实告知。
- **如实报告实际路由**（含静默降级）。模型别名在受限环境或组织白名单下可能被静默替换——藏起来比降级本身更伤人。
- **不带猜测落地计划**。会改变设计的不明确需求先问用户（一次问全）；能查证的假设当场查证，查不了就如实标明计划被阻塞——带猜测落地的计划是这套纪律里最贵的失败方式。
- **不覆盖你的规则**。PER 只编排过程；你的 CLAUDE.md、项目规范、显式要求永远优先。

---

## 目录结构

```
per/
├── SKILL.md                      # 技能主体（英文）：分级、模式、五步流程、红线
├── README.md                     # 本文件（中文）
├── README_EN.md                  # 英文版 README
├── references/
│   ├── model-routing.md          # 模型默认表、优先级、失败协议、成本说明
│   └── subagent-prompts.md       # scout / executor / reviewer 简报模板
├── scripts/
│   └── validate_models.py        # 校验路由表别名、独立性与 FORCE 环境变量
├── tests/
│   └── test_validate_models.py   # 正常/边界/异常用例
├── evals/
│   └── evals.json                # 触发与行为评测用例
└── LICENSE
```

---

## 分发与开源

**面向使用者**：用上面的[三种安装方式](#安装)即可，命令始终是 `/per`。

**面向维护者**：仓库本身可以直接分发（把整个目录给别人，或推到 GitHub 让人 `git clone`），不需要构建步骤。如果希望走 Claude Code 的 plugin 机制（支持 `/plugin marketplace add` 一键安装与统一升级），需要补 `.claude-plugin/marketplace.json` 并调整目录为 `skills/per/`，代价是命令会变成 `/per:per` 这类带前缀形式。

**发布前自检**：

```bash
python scripts/validate_models.py        # 检查路由别名与环境强制变量
python -m pytest tests/ -q               # 10 项回归测试
```

> 注：SKILL.md frontmatter 里的 `model: opus` 是 Claude Code 官方字段（显式 `/per` 调用时让规划轮跑在强模型上），但 skill-creator 的 `package_skill.py` 打包器只认 6 个基础字段、会因它报错。需要打 `.skill` 包时临时删掉这一行即可，Claude Code 运行不受影响。

**重新打包 `.skill`**（可选，仅用于分发包）：`package_skill.py` 只排除根级 `evals`，**不排除 `dist`**，所以要从不含 `dist/` 的干净副本打包，否则新包会把旧包嵌套进去。Windows 下还要开 Python UTF-8 模式，否则 `quick_validate.py` 的 `read_text()` 会按 GBK 解码中文描述而报错：

```bash
PYTHONUTF8=1 PYTHONIOENCODING=utf-8 python -m scripts.package_skill <干净副本>/PER <输出目录>
```

打包前临时删掉副本 `SKILL.md` 里的 `model: opus`，产物是输出目录下的 `PER.skill`。

`evals/` 与 `tests/` 不参与技能运行，可在分发时保留（便于使用者验证）或删除（减小体积）。`dist/` 是打包产物，分发时建议排除。

---

## 常见问题

**Q：用 PER 一定更便宜吗？**
A：不一定。路由的收益来自「不用强模型处理海量执行/读取」；但子代理往返本身有开销。SIMPLE 任务被路由成完整流程反而更贵——这正是分级和「执行可跳过」存在的原因。

**Q：能自动切换我的主会话模型吗？**
A：不能。技能 frontmatter 的 `model` 只影响该轮；PER 通过派子代理时显式传 `model` 来分工，不改变你的会话设置。

**Q：内置 Explore/Plan 子代理能用 haiku 侦察吗？**
A：不能保证——内置 Explore/Plan 跟随父模型。PER 的 scout 用 `general-purpose` + `model: haiku`。

**Q：模型名写错了会立刻报错吗？**
A：不会预校验，首次请求才报错。所以 PER 要求显式传别名、失败时降一档并如实说明。

**Q：降一档「降级」一定更差吗？**
A：不一定，甚至可能完全不同。别名只是标签，很多环境把它们映射到不同厂商的模型（例如某些环境里 `opus`→deepseek、`sonnet`→deepseek-economy、`haiku`→glm、`fable`→kimi）。所以「降一档」只是成本启发式，**不是能力保证**；降级后必须重新验证输出，不能相信档位名称。

**Q：审查一定要独立子代理吗？**
A：STANDARD 可接受你本人审查（你毕竟不是写代码的人）；COMPLEX / CRITICAL 需要独立审查子代理，必要时第二个不同视角的审查者。

**Q：验证命令被权限拦截了怎么办？**
A：如实报告被拦，不要伪造通过、也不要反复重试同一条命令。改用等价的证据：与基线副本对比、跑被允许的检查、或把命令交给用户执行。权限阻塞是「未验证」的事实，不是「已通过」。

**Q：装了 superpowers 这类强触发插件后，被动触发总是别的技能？**
A：正常现象。superpowers 通过 SessionStart hook 注入会话级规则（"任何任务前必须先查技能"），且其子技能用 MUST 语气精确覆盖"新功能/改代码/修 bug"场景。description 级的技能竞争不过 hook 级的强制，这是机制层级差异，不是 PER 的问题。推荐做法：编码任务显式敲 `/per`（100% 可靠）；或禁用强触发插件（`claude plugin disable superpowers@claude-plugins-official`，随时可恢复）让 PER 接管被动触发。两者也可以共存——superpowers 管过程方法论，PER 管模型分工与验证。

**Q：运行超时了，算失败吗？**
A：不算。超时只说明这次运行被截断，必须报告「被截断」及其留下的状态，不能改写成「完成」或「测试失败」。

---

## 反馈与贡献

遇到问题或有改进建议，欢迎在 [Issues](https://github.com/tuxinlab/per/issues) 提出。提交 PR 前请先跑发布前自检（`validate_models.py` + `pytest`），改动 SKILL.md 行为时同步更新中英两份 README 与 `references/`。

---

## License

MIT，见 [LICENSE](LICENSE)。
