# Vibe Coding Standards

**English** · [简体中文](README.zh-CN.md) · [Adoption guide](docs/README.md) · [Local updates](docs/update.md) · [Changelog](CHANGELOG.md) · [MIT](LICENSE)

## 1. Project overview

**Vibe Coding Standards is a software engineering library for AI-assisted development.** It helps developers and teams take over unfamiliar projects, limit the scope of a change, coordinate coding assistants and verify that existing behavior still works before merging.

| Question | Evidence to keep |
| --- | --- |
| Where do I start with a legacy system? | An architecture map, a baseline you ran and open questions |
| Did the change preserve existing behavior? | A promise to preserve, before-and-after results on identical inputs and a counterexample |
| Who can edit which files in parallel? | Task IDs, ownership, dependencies, reviewers and budgets |
| Are passing tests enough to merge? | Results for each acceptance criterion, skipped checks, human review and a rollback plan |
| How can we avoid repeating a mistake? | An incident review, a regression test and evidence that a rule or skill helps |

Reading and copying templates requires no installation. Automation uses Python, Bash, Git and GitHub Actions. Each consuming project maintains its build commands, business tests and release process.

## 2. Structure and workflow

```text
vibe-coding-standards/
├── docs/                     Engineering practices, adoption and evaluation
├── guides/project-takeover/  Handoff steps, prompts and reports
├── templates/                Maps, task briefs, reviews and verify.sh
├── skills/                   Reusable maintenance workflow
├── prompts/                  Review prompts and index
├── examples/                 Fictional change reviews
├── tools/                    Commit, document and ownership checks, local updates
├── tests/                    Library regression tests
├── .github/                  CI and contribution review
└── skills.sources.json       Shared external skill sources
```

```mermaid
flowchart LR
    A[Handoff] --> B[Baseline and architecture map]
    B --> C[Specify work and owners]
    C --> D[Implement and verify]
    D --> E{Human review}
    E -->|Revise| D
    E -->|Accept| F[Merge and release]
    F --> G[Review and add regression tests]
    G --> C
```

### 01. Engineering practices

The [seven-step workflow](docs/engineering.en.md) covers specifications, versioned context, small tasks, isolated work with budgets, tests, commit review and outcome metrics. The detailed Chinese guides cover [file ownership and handoffs](docs/multi-agent-operations.md) and [releases, incidents and technical debt](docs/maintenance-standards.md).

### 02. Project handoff

Use the [handoff guide](guides/project-takeover/README.en.md) to run a build and a core journey on day one, make a reversible change in week one and document monitoring, releases and incident response in month one. Record known failures and the 30/60/90-day plan in the [handoff report](guides/project-takeover/templates/takeover-report.en.md).

### 03. Development templates

Map the [architecture](templates/en/architecture-map.md). Ask [three questions](templates/change-review.md) about present behavior, design history and affected callers. Grade evidence as A for observation or explicit documentation, B for inference from several clues and C for an unverified assumption. Carry these findings into the [task specification](templates/en/task-spec.md) and [merge checklist](templates/en/merge-gate.md).

### 04. Verification

The [Bash template](templates/verify.sh) selects basic checks from project files. Review and adapt it before running commands in a trusted project.

| Stack | Detection | Available checks |
| --- | --- | --- |
| Python | pyproject.toml, requirements.txt, ruff.toml or .ruff.toml | Ruff, pytest |
| Node.js | scripts in package.json | lint, typecheck or type-check, test |
| Go | go.mod | go vet, go test |
| Rust | Cargo.toml | cargo test |
| Java, Android, Flutter | Explicit `VERIFY_PROFILE` | Wrapper tests, Android lint and unit tests, Flutter analysis and tests |

The template fails when no checks run. Node.js projects can set `VERIFY_NODE_REQUIRED="typecheck test"` to require both checks. Otherwise missing categories may appear as SKIP. Compare coverage with the specification. [Configuration example](docs/README.md) · [User journey template](templates/verify-skill.md)

### 05. Maintenance skill

The [bundled skill](skills/project-takeover-maintenance/SKILL.md) connects baseline measurements, risk assessment, regression checks and a handoff report. Use the [evaluation guide](docs/skill-evaluation.md) to compare missed defects, false alarms and review time with and without the skill.

### 06. Prompts

The [prompt index](prompts/README.md) includes a read-only survey, a health check and an improvement plan. Two standalone prompts in Chinese help [trim redundant instructions](prompts/agent-text-audit.md) and [review delivery notes](prompts/pre-merge-review.md).

### 07. Worked review

Add a “Show open tasks only” switch. Only 12 is complete. Each candidate must preserve the order chosen by the user.

| Input order | Filtered result | Decision |
| --- | --- | --- |
| 11, 12, 13 | 11, 13 | Accept |
| 11, 12, 13 | 13, 11 | Reject. The count is correct but the order changed. |
| 13, 12, 11 | 13, 11 | Accept. The user chose descending order. |

The [full exercise](examples/first-change.md) also covers switching the filter off, the empty state, saved data and exports. If the order changes, revert the view change and replay the original input.

### 08. Library checks

Run `python tools/check.py` to check commits, tracked files, documentation, ownership, syntax and tests. See [Contributing](CONTRIBUTING.md). The [documentation checker](tools/check_docs.py) checks required files, local references, simple heading anchors and paired templates. Regression tests cover [documentation](tests/test_docs.py), [check selection](tests/test_verify.py) and [updates](tests/test_update.py). Reviewers still check example conclusions and translation accuracy.

### 09. CI and contributions

[GitHub Actions](.github/workflows/check.yml) runs checks on Windows and Linux for pushes and pull requests. Manual runs also try installing the shared list on a temporary runner. The [PR template](.github/PULL_REQUEST_TEMPLATE.md) calls for positive and negative cases, skipped checks and rollback steps.

### 10. Library and skill updates

Run these commands from a clone with Git and Python 3.10+. Replace the placeholder with the first command’s preview ID. The second command stops if installed state, versions or proposed contents have changed.

```sh
python tools/update.py
python tools/update.py --apply --expect "<Preview ID>"
```

Full updates require a clean local main branch that can fast-forward. Add `--skills-only` to both commands to sync skills independently. Use `--dest` to override `.local/skills/`. The [shared list](skills.sources.json) starts empty. Keep personal additions in `skills.local.json`. [Update and recovery guide](docs/update.md)

## 3. Practice by goal

| Goal | Exercise and acceptance |
| --- | --- |
| Set merge requirements | Assign required, recommended and optional criteria with owners in the [adoption guide](docs/README.md) |
| Plan parallel work | [Check ownership](tools/check_ownership.py), allow shared reads and block overlapping writes or reads during edits |
| Maintain a legacy project | Try [four reviews](examples/maintenance.md) covering refactoring, compatibility, migration and rollback |
| Recover reviewed skills | Export an offline lock and test recovery in a new directory using the [guide](docs/update.md) |
| Measure benefits | Record first-pass results, misses, rework and escaped defects on the [scorecard](templates/evaluation.md) |

**First use**　Start with the [four-field issue](docs/README.md). Teams can pilot the workflow in one module. For legacy systems, record current behavior before scheduling a refactor.

[Contribute](CONTRIBUTING.md) · [Choose an extension](docs/engineering.en.md#choose-an-extension) · [Report an issue](https://github.com/AmberHan/vibe-coding-standards/issues)
