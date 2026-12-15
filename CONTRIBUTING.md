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

在根目录运行以下离线检查。需要 Git、Python 3.10+、Bash 和 Node.js。更新测试使用临时 Git 仓库。Windows 可在 PowerShell 7 中将 Git 的 `bin` 目录加入当前会话的 PATH，确保能找到 Git Bash。

Run these offline checks from the root with Git, Python 3.10+, Bash and Node.js. Update tests use temporary Git repositories. On Windows, make Git Bash available on the current PowerShell 7 session’s PATH.

```sh
python tools/check_docs.py
bash -n templates/verify.sh
python -m unittest discover -s tests -v
git diff --cached --check
```

[自动检查](.github/workflows/check.yml)检查必备文件、本地链接、常用目录下的行内文件路径、简单标题锚点和脚本语法，并运行回归测试。测试用临时项目和模拟命令验证脚本调度。请人工核对示例结论、外部链接和复杂标题。在 [PR](.github/PULL_REQUEST_TEMPLATE.md) 里记录实际结果、未测项和回退步骤。外部贡献者保留自己的 Git 署名。

[CI](.github/workflows/check.yml) checks required files, local links, inline paths under common repository directories, simple heading anchors and shell syntax. Regression tests use temporary projects and mock commands to check which tasks run. Review examples, external links and complex headings manually. Record actual results, gaps and rollback in the [PR](.github/PULL_REQUEST_TEMPLATE.md). External contributors use their own Git identities.
