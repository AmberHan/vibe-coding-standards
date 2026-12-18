# 规则试用记录 · Rule evaluation record

[试验设计 / Trial design](../docs/skill-evaluation.md) · [练习 / Exercises](../examples/maintenance.md)

复制此页，每个场景填一份。A 为原流程，B 仅加入候选规则。开始前确定成本上限、不可漏掉的错误和观察期。未测填空缺原因。

Copy once per scenario. A uses the baseline. B adds only the candidate rule. Set a cost ceiling, critical failures and observation window in advance. Explain missing results.

| 条件 / Context | 试填 / Record |
| --- | --- |
| 规则、版本、负责人 / Rule, revision, owner | |
| 项目基线、工具权限、环境 / Baseline, permissions, environment | |
| 正例、反例、留出案例 / Valid, invalid and held-out inputs | |
| 预期结论、成本上限、观察期 / Expected decisions, cost limit, window | |

| 指标 / Measure | A | B | 证据或未测原因 / Evidence or gap |
| --- | --- | --- | --- |
| 首轮通过任务数 / 总任务数 · First-pass successes / tasks | | | |
| 漏报 / 错误案例 · Misses / invalid cases | | | |
| 误报 / 正确案例 · False alarms / valid cases | | | |
| 评审总分钟 / 任务数 · Review minutes / tasks | | | |
| 返工次数与主因 · Rework count and leading cause | | | |
| 观察期内上线缺陷 / 发布数 · Escaped defects / releases | | | |

分母为零填 N/A。保留分子和分母。示例中 4 个错误案例漏掉 1 个，漏报率为 25%。若该错误属于预定关键项，即使节省时间也要恢复 A，并用留出案例复查。

Use N/A for zero denominators and keep raw counts. One miss in four invalid cases gives 25%. For a critical miss, restore A even if B saved time and replay the held-out case.

- 决定与证据 / Decision and evidence — ___
- 回退动作、复测结果 / Recovery and replay result — ___
- 复核人、日期、下一次观察 / Reviewer, date, next observation — ___
