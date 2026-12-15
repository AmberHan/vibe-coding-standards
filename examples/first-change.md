# 数量对了，顺序呢？ · Right count, wrong order

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [改前三问 / Change review](../templates/change-review.md)

这是一个虚构的评审练习。表中的结果用于示范，未在实际产品上执行。

A fictional review exercise. The results below illustrate a review and do not describe a real test run.

## 任务 · Task

列表当前按用户指定顺序显示 11、12、13，只有 12 已完成。新增筛选开关，保留顺序、原始数据和导出行为。第一次改动只涉及列表显示与相关测试。

The list starts in user-defined order 11, 12, 13. Only 12 is complete. Filter the display without changing order, stored data or exports. Limit the change to the list view and its tests.

| 操作 / Action | 预期 / Expected | 待评审结果 / Candidate | 结论 / Result |
| --- | --- | --- | --- |
| 默认 / Default | 11, 12, 13 | 11, 12, 13 | 通过 / Pass |
| 开启 / On | 11, 13 | 13, 11 | 顺序错误 / Wrong order |
| 关闭 / Off | 11, 12, 13 | 11, 12, 13 | 通过 / Pass |
| 全部完成时开启 / All done, on | 空状态 / Empty | 未测 / Untested | 待验证 / Open |

## 换一组输入 · Try a different input

把原始顺序改为 13、12、11，仍然只有 12 已完成。此时开启筛选应显示 13、11。如果测试只接受升序，就会错误拒绝这次正确结果。

Change the input order to 13, 12, 11 and keep only 12 complete. Filtering should now return 13, 11. A test that always expects ascending order would reject this valid result.

## 评审意见 · Review

**暂缓合并。** 数量断言会漏掉排序变化。要求测试比较有序编号，补上全完成场景，并检查保存的数据与导出行为。若上线后发现顺序变化，回退该独立提交，用同一组编号复测。

**Hold the merge.** A count assertion misses the ordering change. Compare ordered IDs, test the empty state and check saved data and exports. If order changes after release, revert the isolated change and replay the same sequence.

[合并清单](../templates/merge-gate.md) · [Merge checklist](../templates/en/merge-gate.md)
