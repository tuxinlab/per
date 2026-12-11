# PER 评测套件

本目录包含**两套互不兼容**的评测格式（官方文档明确说明两个工具互不读取对方的用例文件），用途不同：

| 格式 | 位置 | 用途 | 运行方式 |
|---|---|---|---|
| skill-creator 格式 | `evals.json` + `fixtures/` + `grading_rubric.md` | 开发期人工核对行为断言 | 按 `grading_rubric.md` 人工/子代理评分 |
| `claude plugin eval` 格式 | `trivial-question/`、`simple-single-file-fix/`、`standard-multi-file-feature/`、`ambiguous-requirement/` | 量化评测：with/without 技能双臂对比、评分器打分、成本统计 | `claude plugin eval`（v2.1.269+） |

## plugin eval 用例结构（官方格式）

每个用例是一个目录：

```
simple-single-file-fix/
├── prompt.md        # 任务提示词
├── case.yaml        # schema_version/name/context.scaffold_script/timeout_seconds/max_turns
├── scaffold.sh      # 准备工作区（仅 --scaffold 时以你身份运行）
└── graders/
    ├── verified-fix.md   # type: llm —— PASS/FAIL 评分标准，judge 模型 3 取 2
    └── ...               # type: tool_used / regex / file_exists / tool_order / baseline
```

## 运行方法

在技能目录根（`SKILL.md` 所在处）执行：

```bash
claude plugin eval . \
  --ablation with-without \      # 无技能基线对比（名字 target 默认开启，路径 target 需显式）
  --case simple-single-file-fix \# 过滤单个用例（不加则跑全部）
  --runs 1 \                     # 每用例运行次数（默认 3）
  --max-cost-usd 3 \             # 硬性成本上限
  --scaffold \                   # 跑 scaffold.sh（只对你自己写的套件用）
  --trust-plugin \               # 非交互环境必须
  --allow-tools Write Edit Bash \# 默认移除写/执行工具，必须显式授予
  --json results.json
```

结果：`aggregates` 含 overallScore / passRate / meanDelta（with 相对 without 的提升）。

## 已实测的平台坑（2026-12）

1. **Windows 原生无法授予 shell**：评测运行要求沙箱后端，Windows 原生没有 → 授 Bash 的用例被拒。免 shell 用例（如 TRIVIAL）可以直接在 Windows 跑。
2. **WSL2 路径**（官方唯一方案）：
   - `apt install bubblewrap socat`（缺 socat 的报错只说 "dependencies are missing"，不说缺哪个）
   - WSL 内原生安装 claude（`npm i -g @anthropic-ai/claude-code`）；用 `wsl -e bash -lc` 跑以获得正确 `HOME`
   - `~/.docker` 内部不能有符号链接（WSL 常把 `contexts` 链到 /mnt/c）——评测运行期间临时 `mv ~/.docker ~/.docker.bak`，跑完恢复。只改链接名没用，它扫的是目录内部
3. **默认超时 300 秒不够**：中档模型跑 SIMPLE 任务会超时。已在 `case.yaml` 设 `timeout_seconds: 600`、`max_turns: 40`。
4. **评测继承全局模型设置**：在 WSL 侧 `~/.claude/settings.json` 里把 `effortLevel` 调低、关掉 thinking，评测更快更便宜。

## 被动触发率评测（2026-12）

`trigger_probe.py` + `trigger-eval.json`：直接测已安装技能的**被动触发**——跑 `claude -p <查询>`，
统计模型是否主动调用 `Skill(per)`。与 skill-creator 的 run_eval 不同，它不注册假技能。

```bash
# 在 WSL/Linux 下，确认 ~/.claude/skills/per 已安装
python3 trigger_probe.py --eval-set trigger-eval.json --cwd <有真实代码的目录> --runs 2 --workers 3
```

### description 优化实测（20 条查询，其中 10 条应触发）

| description 版本 | 应触发召回 | 误触发 |
|---|---|---|
| 纯英文（原版） | 0% | 0% |
| 中文优先 | 17% | 0% |
| 中文 + 默认使用表述 | 25% | 0% |
| **中英双语（当前）** | **50%** | **0%** |

结论与坑：
- **中文用户的查询配中文描述，触发率显著提升**（0% → 50%）；英文触发词要保留，开源受众需要。
- 官方 `run_eval`/`run_loop` 在 CLI 2.1.335 上**失效**：它注册的测试假技能只进 `slash_commands`、
  不进模型可见的 `skills` 列表，导致"应触发全挂、不触发全过"的恒定结果。
- 显式 `/per` 不产生 `Skill` 工具调用（命令直接展开执行），只能测被动触发路径。
- 触发率**高度依赖项目体型**：玩具项目（每个文件 10 行）里模型判断"我自己几秒改完"，
  触发率天然低；真实大项目会更高。不要为提升玩具项目分数而过度 pushy 化，那会导致误触发。
- 单次运行 30–200 秒，2 runs 的样本噪声大；评估显著性需要 3+ runs。
