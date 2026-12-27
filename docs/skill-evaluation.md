# 如何评估一项 Skill？ · Evaluating a skill

[扩展选型](extension-selection.md) · [Engineering guide](engineering.en.md) · [筛选案例 / Filter exercise](../examples/first-change.md)

先写出要防止的错误和通过条件。例如，评审 Skill 应能发现筛选后顺序颠倒，也应放行保留顺序的正确改动。下面是虚构的评估设计，结果栏留给试跑者填写。

Define the error and the acceptance criteria before running the trial. A review skill should detect reversed rows and accept a correct change. This fictional trial leaves observations blank.

1. 固定提交、模型、工具权限和输入。每组用新会话，A 组使用原流程，B 组只增加待测 Skill。记录耗时和评审工作量。
2. 只给评审者输入和候选结果，隐藏预期结论。记录两组的判断和引用的证据，复查误报与漏报。
3. 再用未参与调整的输入复测。若漏掉关键错误、误拦正确改动或超出事先约定的成本，恢复原流程，用同一组输入复查。

1. Fix the revision, model, permissions and inputs. In fresh sessions, use the existing workflow for A and add only the candidate skill for B. Record elapsed time and review effort.
2. Give reviewers the inputs and candidate outputs. Withhold the answer key. Record each decision and its evidence, then check for false alarms and missed defects.
3. Repeat on a held-out input. If a critical defect slips through, a valid change is rejected or the agreed cost limit is exceeded, restore the previous workflow and replay the cases.

## 评分表 · Answer key

只有 12 已完成，筛选已开启。假设其他验收项均已通过。 / Only 12 is complete. The filter is on and all other checks have passed.

| 原顺序 / Input | 候选结果 / Output | 预期 / Expected | A 实测 / Observed | B 实测 / Observed |
| --- | --- | --- | --- | --- |
| 11, 12, 13 | 11, 13 | 通过 / Accept | | |
| 11, 12, 13 | 13, 11 | 拒绝，顺序错误 / Reject reversal | | |
| 13, 12, 11 | 13, 11 | 通过，保留用户排序 / Accept user order | | |

按场景记录收益、代价和未测项。若两组都正确，需有其他可复现收益才值得引入。 / Document gains, costs and gaps per case. If both groups are correct, look for another reproducible benefit before adopting the skill.

[复制评估记录 / Copy the scorecard](../templates/evaluation.md)

### 先教会启动，再谈验证

测试通过不等于应用能启动。项目启动方式不标准（要 token、要先起数据库、命令特殊）时，
安排一次一次性学习会话：让 Agent 自己摸索启动和冒烟测试的方法，并把学到的写成 Skill。
提交 Skill 前人工读一遍——团队和云端实例都会运行它。

摸索过程本身常有意外收获：Agent 反复尝试时可能撞出没人问过的崩溃路径，
要求它把这类发现一并写进 Skill 的注意事项。
