# Vibe Coding Standards

**English** · [简体中文](README.zh-CN.md) · [Adoption guide](docs/README.md) · [Project handoff](guides/project-takeover/README.en.md) · [Worked example](examples/first-change.md) · [MIT](LICENSE)

**Your AI assistant made the change. How do you know the old behavior still works?**

Write down what must stay the same, replay the same inputs and review the result before merging. These checklists, prompts and templates cover project maintenance from the first handoff to rollback. Use them with any coding assistant or on paper.

> The handoff guides, team practices and maintenance templates moved here from [Software Analysis Lab](https://github.com/AmberHan/software-analysis-lab). They are maintained independently. [Find the moved files](docs/README.md#迁移与反馈--migration-and-feedback).

## Try one small change

```text
Add a “Show open tasks only” switch. Leave it off by default.
Preserve sort order and saved data. Leave exports alone.
Given tasks 11, 12, 13 in that order, with only 12 complete:
turning the switch on shows 11, 13. Turning it off restores 11, 12, 13.
Show an empty state when all tasks are complete.
First identify affected files, existing tests and risks. After the change,
report what actually ran, what remains untested and how to roll back.
```

[Review a worked example](examples/first-change.md) where a passing count check hides a sorting error.

## Choose your starting point

| Task | Read | Copy |
| --- | --- | --- |
| Take over a project | [Adoption guide](docs/README.md) · [Project handoff](guides/project-takeover/README.en.md) | [Handoff report](guides/project-takeover/templates/takeover-report.en.md) · [Architecture map](templates/en/architecture-map.md) |
| Plan a change | [Engineering guide](docs/engineering.en.md) | [Task specification](templates/en/task-spec.md) · [Change review](templates/change-review.md) |
| Agree on team practices | [Maintenance skill](skills/project-takeover-maintenance/SKILL.md) | [Project rules](templates/en/global-agent-rules.md) |
| Decide whether to merge | [Verification guide](templates/verify-skill.md) | [Merge checklist](templates/en/merge-gate.md) |

Read and adapt the [Bash template](templates/verify.sh) before using it in a trusted project. It runs project checks and fails if none ran.

## Bring it to your team

Follow the [adoption guide](docs/README.md) to define acceptance criteria for one change and put your actual checks into the review checklist. Keep project-specific commands, tests and releases in the project that runs them.

[Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Discuss a standard](https://github.com/AmberHan/vibe-coding-standards/issues)
