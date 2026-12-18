# 参与贡献 · Contributing

[采用指南 / Adoption guide](docs/README.md) · [更新记录 / Changelog](CHANGELOG.md)

## 改动放在哪里？ · Where to contribute

通用规则、模板、接手方法和教学案例在[本仓提交](https://github.com/AmberHan/vibe-coding-standards/issues)。针对某个工具的命令、测试和兼容性问题请在使用方仓库处理。涉及两边时，分别开任务并相互引用，分别验证和回退。

Submit reusable guidance, templates and examples here. Keep project commands, tests and compatibility fixes with the consuming project. For a change spanning both, link two independently tested changes.

## 怎样说明一条规则有效？ · Show the effect

每次改一个主题，用虚构案例说明要保留的行为、容易漏掉的反例和回退方法。中英文示例的输入和预期结果应一致。请勿提交私人项目资料、实际日志或凭据。

Keep changes focused. Use fictional examples and state the behavior to preserve, a counterexample and a rollback plan. Keep the inputs and expected results consistent across languages. Omit private project materials.

例如，[筛选练习](examples/first-change.md)中两行数据顺序颠倒。写出旧清单为何漏掉它、新清单如何发现它，再确认正确顺序仍可通过。修改模板时核对两种语言和所有引用路径。路径或用法有变化时更新 [CHANGELOG](CHANGELOG.md)。

In the [filter exercise](examples/first-change.md), explain why the previous rule missed reversed rows, then show that the new rule accepts the correct order and catches the reversal. Check both languages and incoming links. Record path or usage changes in the changelog.

## 本地检查 · Local checks

从仓库根目录运行，需 Git、Python 3.10+、Bash 和 Node.js。Windows 推荐 PowerShell 7。入口优先选择标准安装目录中的 Git Bash，也可用 `VERIFY_BASH` 指定可执行文件。

Run from the root with Git, Python 3.10+, Bash and Node.js. On Windows use PowerShell 7. The entry point finds Git Bash in the standard installation or accepts an executable path in `VERIFY_BASH`.

```sh
python tools/check.py
```

[统一入口](tools/check.py)与 [Windows 和 Linux CI](.github/workflows/check.yml) 共用。依次检查提交、已跟踪的 UTF-8 工作区文件、文档、分工样例、Bash 语法、单元测试、未暂存和已暂存差异的空白错误。文档检查包含未忽略的新文档。新增文件暂存后再跑一次密钥检查。测试使用临时 Git 仓库和模拟命令，不替代使用方的实际构建。

[Local checks](tools/check.py) and [CI](.github/workflows/check.yml) cover commits, tracked UTF-8 working files, documentation, the ownership example, Bash syntax, tests and whitespace in unstaged and staged changes. Documentation checks include new, non-ignored pages. Repeat the secret scan after staging new files. Tests use temporary Git repositories and command doubles. Run real builds in consuming projects.

### 提交范围与署名 · Range and attribution

- 默认检查 HEAD。用 `python tools/check.py --since <SHA>` 逐条检查基线之后的提交。合并提交与第一父提交比较。新分支 CI 从默认分支的共同祖先开始，无比较分支的全零基线检查完整历史。无法解析的显式基线报错。
- [提交检查器](tools/check_commits.py)对已登记维护邮箱核对署名，维护提交用 `han`，保留已有账户的历史署名兼容。外部贡献者保留自己的 Git 署名。纯维护范围可加 `--maintenance`。所有提交都检查自动署名与新增行中的密钥模式。姓名和邮箱仅作格式检查，不能验证身份。
- Default checks cover HEAD. Use `python tools/check.py --since <SHA>` for each subsequent commit. Merges use the first parent. New branch CI uses the common ancestor with the default branch. A zero base without a comparison branch scans all history. Invalid explicit bases fail.
- The [commit checker](tools/check_commits.py) checks known maintenance addresses against `han` and the existing account alias. External contributors keep their identities. Use `--maintenance` for maintenance-only ranges. Attribution and added-line secret checks apply to everyone. Names and emails do not authenticate authors.

### 人工复核 · Human review

在 [PR](.github/PULL_REQUEST_TEMPLATE.md) 里对照中英文的参数、正反例、预期结论和回退条件，注明单语变更原因。人工核对外部链接、复杂 Markdown、跳过项与真实环境结果。提交检查仅匹配已知模式，不能证明不存在密钥。

Use the [PR checklist](.github/PULL_REQUEST_TEMPLATE.md) to compare flags, both cases, decisions and recovery across languages. Explain single-language changes. Verify external links, complex Markdown, skipped checks and environment-specific results. Pattern matching cannot establish that a repository contains no secrets.
