# 更新记录 · Changelog

[中文首页](README.zh-CN.md) · [English home](README.md) · [采用指南 / Adoption guide](docs/README.md)

## 2026-12-18

### 质量门棘轮与废弃迁移

- 维护规范新增质量门棘轮（只许收紧、放松须说明并经批准、无数字时记基线只许变好）与废弃迁移一节（先建新再迁后删旧、expand/contract、废弃公告、僵尸代码清理）。机制借鉴 Addy Osmani agent-skills（MIT）的 constraint-driven-development 与 deprecation-and-migration，改写为本仓规范。

## 2026-12-17

### 纠错与验证 · Correction and verification

- 全局规则模板新增「纠错与验证」：同一问题纠正两次还错就清上下文重写提示；验证结果贴命令与最后 20 行输出；停用全大写 IMPORTANT、think hard、手动裁剪上下文等过时技巧。
- The global rules template now covers correction and verification: clear context and rewrite after two failed corrections, report the command and its last 20 lines, and drop outdated tricks such as all-caps IMPORTANT and "think hard".

### 极简实现 · Minimal implementation

- 全局规则模板新增「极简实现」：写新代码前依次查能否不写、项目现有能力、标准库或平台原生功能，都不够才写最小实现，新增依赖或模块须说明查过什么。
- The global rules template now asks for a reuse check before new code: skip or configure, reuse what the project has, prefer the standard library or platform, then write the smallest implementation.

## 2026-12-16

### 项目导览 · Project overview

- 中英文首页新增模块地图、协作流程和演进方向。[筛选案例](examples/first-change.md)增加降序输入，检查评审能否保留用户顺序。
- 新增[提示词索引](prompts/README.md)。接手步骤保留 01–03。原 07-agent-text-audit.md 和 08-security-audit.md 分别迁至[规则审查](prompts/agent-text-audit.md)和[合并前复核](prompts/pre-merge-review.md)。
- Both homepages now describe the modules, workflow and next steps. The review exercise includes descending input. Update references to prompts 07 and 08 using the [prompt index](prompts/README.md). Handoff steps 01–03 keep their paths.

### 本地更新 · Local updates

- [本地更新](docs/update.md)支持规范库快进、Skill 同步、指定目录和个人清单。使用 `--expect` 可在版本或内容偏离预览时停止。[共享清单](skills.sources.json)默认留空，手动工作流在临时环境试装。
- The [updater](docs/update.md) supports fast-forward updates, skill sync, custom destinations and personal sources. Pass `--expect` to stop on preview drift. Manual workflow runs test the shared list, which starts empty.

### 验证与评审 · Verification and review

- [验证模板](templates/verify.sh)从 Node.js 的 scripts 字段识别命令，支持两种类型检查名称和两种 Bun 锁文件。可在[采用指南](docs/README.md)中查看如何用 `VERIFY_NODE_REQUIRED` 拦下缺失的必需项。
- 统一中英文任务规格和合并条件，补齐 [Skill 评估指南](docs/skill-evaluation.md)。文档检查增加行内路径和简单标题锚点，CI 增加离线回归测试。

The [Bash template](templates/verify.sh) reads Node.js scripts, recognizes both type check names and both Bun lockfiles, and supports [required checks](docs/README.md). The bilingual review criteria now match. Added a [skill evaluation guide](docs/skill-evaluation.md), inline path and heading checks, and offline CI tests.

## 2026-12-15

- 发布[项目接手指南](guides/project-takeover/README.md)、[维护 Skill](skills/project-takeover-maintenance/SKILL.md)、团队协作规范与评审模板。
- 增加[筛选功能评审示例](examples/first-change.md)和[项目采用指南](docs/README.md)，提供文档与脚本语法检查。

Published the [handoff guide](guides/project-takeover/README.en.md), [maintenance skill](skills/project-takeover-maintenance/SKILL.md), team practices and review templates. Added a [worked review](examples/first-change.md), an [adoption guide](docs/README.md) and checks for documentation and shell syntax.
