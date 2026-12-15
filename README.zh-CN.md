# Vibe Coding Standards

[English](README.md) · **简体中文** · [如何采用](docs/README.md) · [接手指南](guides/project-takeover/README.md) · [实战示例](examples/first-change.md) · [MIT 许可](LICENSE)

**让 AI 改完代码后，你怎么知道原有功能还能用？**

用一份短任务单说清楚改动边界，拿同一组输入复查结果，再决定是否合并。这里收录了接手旧项目、与 AI 协作、评审和回退时用得上的规范与模板。可以单独使用，无需安装工具或指定模型。

> 项目接手、团队协作和维护模板已从 [Software Analysis Lab](https://github.com/AmberHan/software-analysis-lab) 迁入本仓库，今后在这里独立更新。[查看迁移说明](docs/README.md#迁移与反馈--migration-and-feedback)。

## 从一个小改动开始

假设你要给任务列表加一个「只看未完成」开关。把下面这段交给你的编程助手，看看它能否说清楚哪些行为需要保留。

```text
目标：给任务列表增加「只看未完成」，默认关闭。
保持：原有排序和已保存的数据不变。暂不修改导出功能。
验收：三条记录按 11、12、13 排列，只有 12 已完成。
开启后显示 11、13，关闭后恢复 11、12、13。全部完成时显示空状态。
先指出涉及的文件、现有测试和风险。改动后给出实际测试结果、未测项和回退办法。
```

[查看完整示例](examples/first-change.md)，对照一次看似通过却改变了排序的改动。

## 按你现在的任务选

| 我现在要做什么 | 先读 | 可复制的材料 |
| --- | --- | --- |
| 接手一个老项目 | [第一天到第一个月](guides/project-takeover/README.md) | [交接报告](guides/project-takeover/templates/takeover-report.md) · [架构地图](templates/architecture-map.md) |
| 让 AI 做一次小改动 | [团队协作七步法](docs/team-ai-workflow.md) | [任务规格](templates/task-spec.md) · [改前三问](templates/change-review.md) |
| 约定团队规则 | [多人和多助手协作](docs/multi-agent-operations.md) | [项目规则](templates/global-agent-rules.md) · [精简指引](prompts/07-agent-text-audit.md) |
| 判断能否合并 | [日常维护与回退](docs/maintenance-standards.md) | [合并清单](templates/merge-gate.md) · [验证步骤](templates/verify-skill.md) |
| 选择合适的工具 | [扩展选型](docs/extension-selection.md) | [项目维护 Skill](skills/project-takeover-maintenance/SKILL.md) |

[验证脚本模板](templates/verify.sh)会运行目标项目的检查。先审阅并按项目调整，只在可信环境中使用。没有跑到任何检查时会返回失败。

## 在团队里使用

先按[采用指南](docs/README.md)给一项小需求写明验收条件，再把项目的实测命令放进评审清单。通用规则在这里更新，项目自己的命令、测试和发布流程留在各自仓库。

## 参与贡献

欢迎用一个可复现的小例子说明哪条规则能避免返工。[贡献指南](CONTRIBUTING.md)介绍了本地检查方法。[查看更新](CHANGELOG.md) · [反馈规范问题](https://github.com/AmberHan/vibe-coding-standards/issues)
