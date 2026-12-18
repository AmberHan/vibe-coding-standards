# Vibe Coding Standards

[English](README.md) · **简体中文** · [采用指南](docs/README.md) · [本地更新](docs/update.md) · [更新记录](CHANGELOG.md) · [MIT](LICENSE)

## 一、项目整体介绍

**Vibe Coding Standards 是一套面向 AI 辅助编程的软件工程规范库。** 它帮助个人开发者和团队接手陌生项目、约束 AI 的修改范围、组织多人协作，并在合并前确认原有功能仍然可用。

一项改动从提出到上线，要能回答五个问题。

| 开发者遇到的问题 | 这套规范要求留下的证据 |
| --- | --- |
| 接手旧系统，先看哪里？ | 一张架构地图、一组实际跑过的基线、尚待确认的问题 |
| AI 改了代码，原有行为还能用吗？ | 必须保留的行为、相同输入下的前后结果、能推翻结论的反例 |
| 多个助手一起开发，谁能改哪些文件？ | 任务编号、文件归属、依赖、评审人和执行预算 |
| 测试通过，就可以合并吗？ | 每条验收条件对应的结果、跳过项、人工评审和回退办法 |
| 怎样减少下一次返工？ | 故障复盘、回归测试，以及经过对照验证的规则或 Skill |

只读文档和复制模板无需安装。自动化部分使用 Python、Bash、Git 和 GitHub Actions。使用方负责自己的构建命令、业务测试与发布流程。

## 二、项目结构和模块关系

```text
vibe-coding-standards/
├── docs/                     工程规范、采用指南与评估方法
├── guides/project-takeover/  接手步骤、提示词和交接报告
├── templates/                架构、任务、评审模板与 verify.sh
├── skills/                   可按需加载的维护工作流
├── prompts/                  专项复核提示词和统一索引
├── examples/                 虚构的变更评审案例
├── tools/                    提交、文档、分工检查与本地更新
├── tests/                    规范库自身的回归测试
├── .github/                  自动检查与贡献评审
└── skills.sources.json       团队共享的外部 Skill 来源
```

```mermaid
flowchart LR
    A[接手项目] --> B[建立基线与架构地图]
    B --> C[写任务规格并分工]
    C --> D[开发与验证]
    D --> E{人工评审}
    E -->|未通过| D
    E -->|通过| F[合并与发布]
    F --> G[复盘与回归测试]
    G --> C
```

### 01　工程规范与方法论

[团队七步法](docs/team-ai-workflow.md)从规格先行、上下文版本化和任务拆分开始，再约定分支、隔离环境和预算，最后以测试、逐提交评审和指标复盘判断效果。[多助手协作](docs/multi-agent-operations.md)细化了文件分工与人工接管条件。[维护规范](docs/maintenance-standards.md)覆盖发布、回退、故障和技术债。

### 02　项目快速接手

[接手指南](guides/project-takeover/README.md)把陌生项目拆成几个可验证的阶段。第一天跑通构建和核心路径，第一周完成一次可回退的小改动，第一个月补齐监控、发布和故障手册。用[交接报告](guides/project-takeover/templates/takeover-report.md)记录已知失败与 30/60/90 天计划。

### 03　标准化开发模板

从[架构地图](templates/architecture-map.md)定位影响范围，用[改前三问](templates/change-review.md)查明当前行为、历史动机和受影响的调用方。证据分为 A 级直接观察或明确记录、B 级多条线索支持的推断、C 级待验证假设。把结论写进[任务规格](templates/task-spec.md)，合并前对照[评审清单](templates/merge-gate.md)逐条复核。

### 04　自动化验证

[验证脚本模板](templates/verify.sh)按项目文件选择基础检查。请先审阅，在可信项目中按实际命令调整。

| 技术栈 | 识别依据 | 可运行的检查 |
| --- | --- | --- |
| Python | pyproject.toml、requirements.txt、ruff.toml 或 .ruff.toml | Ruff、pytest |
| Node.js | package.json 中的 scripts | lint、typecheck 或 type-check、test |
| Go | go.mod | go vet、go test |
| Rust | Cargo.toml | cargo test |
| Java、Android、Flutter | 显式选择 `VERIFY_PROFILE` | 包装脚本测试、Android lint 与单测、Flutter 分析与测试 |

没有任何检查执行时，脚本返回失败。Node.js 项目可用 `VERIFY_NODE_REQUIRED="typecheck test"` 要求两项都存在。未声明时，缺少的类别可能显示 SKIP，仍需对照任务单确认覆盖范围。[配置示例](docs/README.md) · [用户路径验证模板](templates/verify-skill.md)

### 05　项目维护 Skill

[接手与维护 Skill](skills/project-takeover-maintenance/SKILL.md)把建立基线、识别热点、设计回归检查和编写交接报告串成一套可重复执行的流程。用[评估指南](docs/skill-evaluation.md)比较使用前后的漏检、误报与评审时间，再决定是否推广。

### 06　专项提示词

[提示词索引](prompts/README.md)包含只读盘点、健康检查和优化方案三个接手步骤。日常维护还可以独立使用[规则精简](prompts/agent-text-audit.md)和[合并前材料复核](prompts/pre-merge-review.md)。

### 07　实践案例

给列表加一个「只看未完成」开关，只有 12 已完成。下面三次评审检验同一个约定，即保留用户排序。

| 原始顺序 | 筛选结果 | 结论 |
| --- | --- | --- |
| 11、12、13 | 11、13 | 通过 |
| 11、12、13 | 13、11 | 拒绝，数量正确但顺序颠倒 |
| 13、12、11 | 13、11 | 通过，用户本来就按降序排列 |

[完整案例](examples/first-change.md)还要求检查关闭开关、全部完成、数据保存和导出行为。顺序回归时撤回显示层改动，用原输入复测。

### 08　仓库质量检查

运行 `python tools/check.py` 一次检查提交、已跟踪文件、文档、分工样例、脚本和回归测试。详见[贡献指南](CONTRIBUTING.md)。[文档检查器](tools/check_docs.py)核对必备文件、本地引用、简单标题锚点及双语模板。回归测试分别检查[文档](tests/test_docs.py)、[验证脚本](tests/test_verify.py)和[更新工具](tests/test_update.py)。案例结论和语言是否等价仍需人工复核。

### 09　持续集成与贡献管理

[GitHub Actions](.github/workflows/check.yml)在推送和 PR 时在 Windows 和 Linux 上运行检查。手动触发时还会在临时环境试装共享 Skill。[贡献模板](.github/PULL_REQUEST_TEMPLATE.md)要求用同一组正反例解释规则变更，并记录未测项与回退方法。

### 10　规范库与 Skill 更新

在克隆的仓库根目录使用 Git 和 Python 3.10+。先预览，再用输出的校验值替换第二行的占位符。安装现状、版本或待安装内容改变时，更新会停止。

```sh
python tools/update.py
python tools/update.py --apply --expect "<Preview ID>"
```

完整更新只快进干净的本地 main 分支。只同步 Skill 时，两条命令都加 `--skills-only`。默认安装到 `.local/skills/`，可用 `--dest` 指定目录。[共享清单](skills.sources.json)默认留空，个人可另建 `skills.local.json`。[更新与恢复指南](docs/update.md)

## 三、按场景深入练习

| 目标 | 材料与验收 |
| --- | --- |
| 明确哪些条件阻止合并 | 按[采用指南](docs/README.md)区分必须、推荐、可选，并指定负责人 |
| 安排并行任务 | [检查文件分工](tools/check_ownership.py)，放行共享读取，阻止读写和写写冲突 |
| 练习旧系统维护 | 在[四个练习](examples/maintenance.md)中复核重构、接口兼容、迁移和发布回退 |
| 恢复已评审的 Skill 组合 | 按[恢复指南](docs/update.md)导出离线锁文件，换新目录复测 |
| 衡量实际收益 | 用[评估表](templates/evaluation.md)记录首轮通过率、漏报、返工和上线缺陷 |

**第一次使用**　个人开发者可复制[四行任务单](docs/README.md)。团队可先在一个模块试用七步法。接手遗留系统时先记录现有行为，再安排重构。

[参与贡献](CONTRIBUTING.md) · [扩展选型](docs/extension-selection.md) · [反馈问题](https://github.com/AmberHan/vibe-coding-standards/issues)
