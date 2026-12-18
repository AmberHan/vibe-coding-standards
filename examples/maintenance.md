# 从重构到回退的四次评审 · Four maintenance reviews

[采用指南 / Adoption](../docs/README.md) · [分工样例 / Ownership](ownership.json) · [评估记录 / Scorecard](../templates/evaluation.md)

虚构的任务清单项目准备替换旧实现。每一节都能独立试做。先遮住结论，用同一输入评审两个候选结果。以下数字是练习条件，实际项目自行确定阈值。

A fictional task list is replacing its legacy implementation. Try each review independently. Hide the verdict and evaluate both candidates on the same input. Set thresholds locally when adapting the exercises.

## 1. 遗留模块重构 · Refactor a legacy module

旧导出器按用户顺序输出 ID，保留重复项，空列表输出空字符串。替换内部循环前先把下列结果写成特征测试，并记录导出前后的存储快照。

The exporter preserves order and duplicates. An empty list produces an empty string. Capture the following behavior and compare storage snapshots before and after export.

| 输入 / Input | 保持行为 / Accept | 引入回归 / Reject |
| --- | --- | --- |
| `[13, 11, 13]` | `"13,11,13"` | `"11,13"` |
| `[]` | `""` | `null` |

只断言包含 11 和 13 会漏掉去重和重排。若输出不同或发生写入，恢复旧循环，重跑两组输入并比对快照。

Membership checks miss both deduplication and sorting. On different output or a write, restore the loop, replay both inputs and compare snapshots.

## 2. 接口兼容 · Keep old clients working

客户端 v1 按整数读取 `id`。新客户端需要 `label`。以任务 11、标签 A 分别跑两版客户端，旧客户端允许未知字段。

Client v1 reads an integer `id` and ignores unknown fields. The new client needs `label`. Replay task 11 with label A on both clients.

| 响应 / Response | 旧客户端 / v1 | 新客户端 / v2 | 判定 / Decision |
| --- | --- | --- | --- |
| `{"id":11,"label":"A"}` | 11 | 11, A | 通过 / Accept |
| `{"id":"11","label":"A"}` | 类型错误 / Type error | 11, A | 拒绝 / Reject |

只看 HTTP 200 会漏掉类型变化。失败时切回旧序列化器，暂停新客户端发布，重放 v1 请求。移除旧字段前公告替代字段、迁移方法与日期。

A status check misses the type change. Restore the serializer, pause the new client release and replay v1. Announce the replacement, migration and date before removing a field.

## 3. 数据迁移 · Migrate a database column

把 `done` 迁至 `state`。先加可空列并双写。11 为未完成，12 已完成。回填开始后将 11 改为完成，再让拿到旧快照的回填任务重试两次。

Add a nullable `state` column alongside `done` and write both. Task 11 starts open and 12 is done. Complete 11 during backfill and retry the old snapshot twice.

- 通过。只回填仍为空的行，两个任务均为完成，两列不一致数为 0。切读后保留旧列和双写至观察期结束。
- 拒绝。按旧快照覆盖 11，使新列回到未完成。即使行数不变也停止切读。恢复旧列读取，保留双写，修复差异后重放。
- Accept a backfill conditional on the new field still being null. Both tasks end done with zero mismatches. Keep the old field and dual writes through observation.
- Reject overwriting 11 with stale data even if counts match. Route reads to the old field, keep dual writes, reconcile and replay.

## 4. 发布与回退 · Rehearse a release

在测试环境分别回放两组 100 次请求。基线有 1 次错误。约定每 100 次超过 2 次错误即关闭新路径。回退后再跑同一组，核对导出顺序和写入次数。

In staging, replay two batches of 100 requests. The baseline has one error. Disable the new path above two errors per 100. After recovery repeat the batch and check export order and write counts.

| 错误数 / Errors | 操作 / Action | 验收 / Acceptance |
| --- | --- | --- |
| 2 | 继续观察 / Continue monitoring | 顺序、写入次数与基线一致 / Order and writes match baseline |
| 3 | 关闭开关，恢复旧路径 / Disable the flag and restore the old path | 复测不超过 2 次错误且行为一致 / At most two errors and matching behavior |

若回退后仍超限，暂停发布，保存时间线并交给值班负责人。 / If recovery still exceeds the threshold, hold the release, preserve the timeline and escalate to the on-call owner.

## 并行与交接 · Parallel work and handoff

```sh
python tools/check_ownership.py examples/ownership.json
```

示例里 view 和 tests 都读 `spec/order.md`，各自写不同文件，可以并行。给 tests 的 write 加上 `src/list.py` 后应报冲突。若 tests 要读取 view 正在改的文件，也应拆成两批。先让 view 交接，再从其提交启动 tests。

Both tasks may read `spec/order.md` and write different files. Adding `src/list.py` to the tests write list must fail. If tests needs the file while view is writing it, schedule two batches and start tests from the reviewed view revision.

| 交接项 / Handoff | 试填 / Example |
| --- | --- |
| 任务与状态 / Task and status | view 完成，tests 待复测 / view complete, tests pending replay |
| 基线与变更 / Base and change | 记录实际提交号，仅修改 `src/list.py` / Record actual revision, only `src/list.py` changed |
| 证据与缺口 / Evidence and gaps | 降序样例通过，导出未测 / Descending case passed, export untested |
| 接收人和预算 / Owner and budget | tests 负责人，最多两轮，超限交人工 / Tests owner, two rounds then human review |
| 回退 / Recovery | 顺序改变则恢复原视图并重放 / Restore the view and replay if ordering changes |

每批列出仓库相对文件路径。检查器统一斜杠和大小写，拒绝通配符。它检查计划中的冲突，实际改动、链接别名、预算和交接证据仍由评审人核对。

Use literal repository-relative paths per batch. The checker normalizes slashes and case, and rejects globs. Review actual edits, link aliases, budgets and handoff evidence separately.
