# 怎样在项目里采用这套规范？ · Adoption guide

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [示例 / Example](../examples/first-change.md) · [贡献 / Contribute](../CONTRIBUTING.md)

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
2. 把模板里的 `scripts/verify.sh` 换成项目实际可用的命令。先在可信环境跑一次，记录成功和失败时的结果。使用[脚本模板](../templates/verify.sh)前先审阅，没检测到检查项时它会返回失败。
3. 在项目中记录采用的版本和本地差异。规范更新时审查差异，选定要采用的规则，用原案例验证后再提交。若规则导致误判，恢复上一版规则并复测。

Keep lasting conventions in your existing contributor guide or [project rules](../templates/en/global-agent-rules.md). Keep task-specific details in the issue. Replace `scripts/verify.sh` with the project's actual checks and record a passing and a failing case. Review the optional Bash template before use. It fails when it finds no checks.

Record the source revision and local adaptations. Review later changes against the original example before adopting them. If a rule causes an incorrect decision, restore the previous rule and replay the case.

## 迁移与反馈 · Migration and feedback

这些规范从 [Software Analysis Lab](https://github.com/AmberHan/software-analysis-lab) 迁入。原 `playbooks/project-takeover/` 现为 [guides/project-takeover/](../guides/project-takeover/README.md)。提示词 07、08 沿用原编号，使用时无需前置步骤。通用指南和模板问题请在[本仓反馈](https://github.com/AmberHan/vibe-coding-standards/issues)。

The standards moved here from Software Analysis Lab. The handoff guide now lives under [guides/project-takeover](../guides/project-takeover/README.en.md). Prompts 07 and 08 keep their original numbers and can be used independently. Report analysis, CLI or report issues in [Software Analysis Lab](https://github.com/AmberHan/software-analysis-lab/issues).
