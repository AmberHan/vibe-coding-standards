# 怎样在项目里采用这套规范？ · Adoption guide

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [示例 / Example](../examples/first-change.md) · [本地更新 / Local updates](update.md) · [贡献 / Contribute](../CONTRIBUTING.md)

从下一次改动开始。选一个能单独回退的小任务，在自己的 Issue 或 PR 里填下面四项。阅读和使用模板无需安装，也无需下载其他仓库。

Start with one change you can revert on its own. Fill in four fields in your issue or PR. You can use the templates in a browser without installing a tool or cloning another project.

| 记录什么 / Field | 试填 / Example |
| --- | --- |
| 范围 / Scope | 增加“只看未完成”开关，只改列表显示和测试。 / Add a filter to the list view and its tests. |
| 保持不变 / Preserve | 保留用户排序、存储内容和导出行为。 / Preserve order, saved data and exports. |
| 如何验收 / Acceptance | 只有 12 完成时，开启后 11、13，关闭后 11、12、13。全部完成时应显示空状态。 / With only 12 done, expect 11, 13 when on and 11, 12, 13 when off. All done should yield an empty view. |
| 何时回退 / Rollback | 顺序改变就撤回显示层改动，再按原顺序复测。 / If order changes, revert the view change and replay the same input. |

**评审时试一试**　如果结果是 13、11，数量断言仍会通过。请在[示例](../examples/first-change.md)里找到被破坏的约定，再决定是否合并。

**Try the review** — A result of 13, 11 passes a count check. Use the [example](../examples/first-change.md) to identify the broken promise and decide whether to merge.

## 如何确定优先级 · Rule levels

| 级别 / Level | 如何执行 / Decision | 筛选练习 / Filter example |
| --- | --- | --- |
| 必须 / Required | 未通过或未执行时暂停合并 / Hold the merge on failure or missing evidence | 比对有序 ID，拒绝把 11、13 变成 13、11 / Compare ordered IDs and reject a reversed pair |
| 推荐 / Recommended | 默认采用，省略时说明理由 / Use by default and explain omissions | 加入降序输入验证用户偏好 / Add descending input to check user preference |
| 可选 / Optional | 按项目收益选用 / Choose when useful locally | 保存一次演示录像 / Keep a demo recording |

在任务单标明每项验收的级别和负责人。项目已要求的检查仍须执行。用[维护练习](../examples/maintenance.md)演练异常与交接，用[评估记录](../templates/evaluation.md)决定是否长期采用。

Assign a level and owner to each criterion. Keep existing project requirements binding. Try the [maintenance exercises](../examples/maintenance.md) and use the [scorecard](../templates/evaluation.md) to decide on adoption.

## 按工作阶段选材料 · Choose by task

| 场景 / Situation | 可以直接用的材料 / Resources | 完成标志 / Result |
| --- | --- | --- |
| 第一次接手 / Handoff | [接手步骤](../guides/project-takeover/README.md) · [English walkthrough](../guides/project-takeover/README.en.md) · [维护 Skill](../skills/project-takeover-maintenance/SKILL.md) | 记录可复现的基线和未知项 / Baseline and open questions |
| 准备变更 / Planning | [改前三问](../templates/change-review.md) · [任务规格](../templates/task-spec.md) · [Task brief](../templates/en/task-spec.md) | 约定范围、反例和验收人 / Scope, counterexample and reviewer |
| 多人协作 / Teamwork | [七步法](team-ai-workflow.md) · [多助手协作](multi-agent-operations.md) · [Engineering guide](engineering.en.md) | 划分文件和责任，标清依赖 / File ownership and dependencies |
| 验证和合并 / Review | [验证方法](../templates/verify-skill.md) · [合并清单](../templates/merge-gate.md) · [Merge checklist](../templates/en/merge-gate.md) | 记录实际结果、未测项和决定 / Results, gaps and decision |
| 持续维护 / Maintenance | [维护规范](maintenance-standards.md) · [扩展选型](extension-selection.md) · [Engineering guide](engineering.en.md#maintain-a-baseline) | 写下恢复步骤，复盘后补回归检查 / Recovery steps and a regression check |

## 放进自己的项目 · Apply it locally

1. 将长期有效的约定写入项目已有的贡献指南或[协作规则](../templates/global-agent-rules.md)。把一次性的范围和验收条件留在任务单里。
2. 在任务单里列出项目必需的命令，先在可信环境跑一次，记录成功和失败时的结果。使用[脚本模板](../templates/verify.sh)前先审阅，没检测到检查项时它会返回失败。
3. 在项目中记录采用的版本和本地差异。规范更新时审查差异，选定要采用的规则，用原案例验证后再提交。若规则导致误判，恢复上一版规则并复测。

Keep lasting conventions in your existing contributor guide or [project rules](../templates/en/global-agent-rules.md). List required commands in the issue and record a passing and a failing case. Review the optional Bash template before use. It fails when it finds no checks.

Record the source revision and local adaptations. Review later changes against the original example before adopting them. If a rule causes an incorrect decision, restore the previous rule and replay the case.

## 验证脚本的范围 · What the script checks

从可信项目的根目录运行。模板按文件识别 Python、Node.js、Go 和 Rust 项目。对 Node.js 项目，它读取 `package.json` 的 `scripts`，依次运行已配置的 `lint`、`typecheck`、`type-check` 和 `test`。未配置的类别会标为 `SKIP`。读取配置失败或任一命令失败都会返回非零状态。

Node.js 项目可通过环境变量声明必需项。以下命令要求类型检查和测试，允许缺少 lint。可选名称为 `lint`、`typecheck`、`test`，空格分隔，`type-check` 脚本也满足 `typecheck`。拼写错误、缺少必需项或缺少清单时检查失败。未设置变量时仍按已配置项运行。

```bash
VERIFY_NODE_REQUIRED="typecheck test" bash templates/verify.sh
```

逐项对照任务单和脚本输出。若缺少必需的检查，或项目另有构建、集成测试等命令，需单独执行并记录结果。任何必需项未通过或未执行都应暂缓合并。

Run from the root of a trusted project. The template detects Python, Node.js, Go and Rust projects. For Node.js it reads `scripts` in `package.json` and runs configured entries in the order `lint`, `typecheck`, `type-check` and `test`. Missing categories appear as `SKIP`. A configuration read error or any failed command produces a nonzero exit.

Set `VERIFY_NODE_REQUIRED` to a space-separated list drawn from `lint`, `typecheck` and `test`. The example requires type checks and tests. A `type-check` script also satisfies `typecheck`. Unknown categories, missing required scripts or a missing manifest fail the check. Leaving the variable unset preserves automatic detection.

Compare the output with the task specification. Run and record missing required checks separately, including builds or integration tests where applicable. Hold the merge if any required check failed or did not run.

### 项目适配 · Project options

独立的 `ruff.toml` 或 `.ruff.toml` 也会触发 Ruff 检测。本机未安装且未使用 uv 时会标记跳过。Node 优先读取 `packageManager` 中的 npm、pnpm、yarn 或 bun，未知值报错。未声明时按 pnpm、Yarn、Bun 锁文件顺序选择，最后默认 npm。版本号不负责安装或切换运行时。

A separate `ruff.toml` or `.ruff.toml` triggers Ruff detection. Without uv, a missing Ruff executable is skipped. A declared `packageManager` selects npm, pnpm, yarn or bun. Unsupported values fail. Otherwise lock files select pnpm, Yarn or Bun in that order, falling back to npm. Provision the requested version separately.

从可信项目根目录按需选择一行。附加检查与自动检测的检查一起运行。先确认项目的包装脚本、SDK、变体名和任务名，必要时按项目调整。

Choose one extra profile from a trusted project root. Automatic checks still run. Verify wrapper scripts, SDKs, variant and task names locally before use.

```bash
VERIFY_PROFILE=java bash templates/verify.sh
VERIFY_PROFILE=android bash templates/verify.sh
VERIFY_PROFILE=flutter bash templates/verify.sh
```

| 配置 / Profile | 命令 / Commands | 复核 / Review |
| --- | --- | --- |
| java | `bash ./gradlew test` 或 / or `bash ./mvnw test` | 优先 Gradle，缺少两者时报错 / Gradle first, fail if neither exists |
| android | `bash ./gradlew lintDebug testDebugUnitTest` | 另测设备交互 / Test device flows separately |
| flutter | `flutter analyze` 和 / and `flutter test` | 另测平台集成 / Verify platform integration separately |

## 反馈与改进 · Feedback

如果一条规则漏掉了实际问题，或把合理改动判成错误，请在[本仓提交反馈](https://github.com/AmberHan/vibe-coding-standards/issues)。附上模板路径和一个虚构示例，说明你期望的结果和实际结果。[贡献指南](../CONTRIBUTING.md)列出了提交前的检查步骤。

If a rule misses a problem or rejects a valid change, [open an issue](https://github.com/AmberHan/vibe-coding-standards/issues). Include the template path and a fictional example showing expected and actual results. See [Contributing](../CONTRIBUTING.md) for local checks.
