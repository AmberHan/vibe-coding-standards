# Maintaining a project with an AI assistant

[Library](../README.md) · [Handoff guide](../guides/project-takeover/README.en.md) · [Example change](../examples/first-change.md)

This is the English field guide to the team workflows in the library. Use the linked Chinese originals for the full discussion and source notes.

## Plan a reviewable change

[团队工作流](team-ai-workflow.md) · [多 Agent 协作](multi-agent-operations.md)

1. Write a [task specification](../templates/en/task-spec.md). State which existing behaviors matter, what will change and how you will decide if it worked.
2. Record project-specific constraints in version control. A short [rules file](../templates/en/global-agent-rules.md) and a [map of dependencies](../templates/en/architecture-map.md) are useful starting points.
3. Split the work into changes that can be reviewed and reverted separately. Give each task an owner, a file list, a dependency list and one observable outcome.
4. Match autonomy to the consequences of a mistake. Keep experiments isolated and set time and cost limits. Parallel tasks need separate working directories and clear ownership of each file.
5. Reproduce the problem with a test. For legacy behavior, capture real inputs, outputs, failures and side effects before replacing a component. Keep private data out of fixtures.
6. Review the diff against the original specification. Evaluate each [merge check](../templates/en/merge-gate.md) and record any gaps. Identify the person responsible for the final decision.
7. Track elapsed time, first-pass test results, review effort and escaped defects. Compare equivalent tasks before adopting a change in process.

## Maintain a baseline

[维护规范](maintenance-standards.md)

Use a quick loop during development and a full test pass before release. Adapt the [Bash template](../templates/verify.sh) to the target project. This repository uses the commands in [Contributing](../CONTRIBUTING.md).

For behavior changes, include the expected observation, a rollback trigger and recovery steps. Separate refactors from changes in behavior. When replacing a component, replay the baseline and record every skipped case and accepted difference. Prioritize work by expected user benefit, operational risk and the ongoing cost of maintenance.

After an incident, restore service first. Document the timeline, the cause and why the problem escaped detection. Add a regression test or alert for the specific failure. For example, the [filter exercise](../examples/first-change.md) shows why a test should compare the ordered IDs as well as the count.

### Quality thresholds

Record current coverage, warning counts and bundle sizes with units and commands when no threshold exists. Keep the best verified baseline as the next limit. Explain any suppression, skipped test, weaker assertion or relaxed threshold in the diff and get human approval. Replay the original input and a counterexample before accepting an exception.

### Deprecation and migration

Inventory callers including scripts, scheduled jobs and integrations. Announce the replacement, migration procedure and removal date. Distinguish advisory migrations from mandatory deadlines. Run both paths during transition, switch gradually and retain the old path through observation. For schema changes add the new column, dual write, backfill and reconcile before switching reads. Remove obsolete code and columns separately after confirming usage has stopped, testing recovery and running the full suite.

Use the [rule levels](README.md), [parallel handoff and migration cases](../examples/maintenance.md) and [evaluation record](../templates/evaluation.md) when adapting this guidance.

## Choose an extension

Keep ordinary findings out of the repository. Keep actionable decisions in a project log. Adopt only when a reproducible gain addresses a specific gap, independent user feedback supports the change, and the benefit justifies the ongoing cost. Stars and author claims alone are insufficient. If evidence is missing, state what would justify another review. Prefer improving an existing tool to installing an overlapping bundle.

[扩展选型](extension-selection.md) · [Evaluate a skill](skill-evaluation.md)

| Need | Starting point | Check before adopting |
| --- | --- | --- |
| A short convention that applies everywhere | Project rules | Would removing the text change behavior? |
| A repeatable multi-step task | Skill | Can a user recognize the trigger and inspect the result? |
| A deterministic check | Script or hook | Does the failure produce a useful, nonzero exit? |
| Structured access to an external system | MCP integration | Can a smaller local tool do the job with less access? |
| Shared distribution of several components | Plugin | Who maintains and updates the bundle? |

Record the source, license, version, supported inputs, data handling and maintenance status. Review scripts before installing. Try a harmless fixture first. Compare the same input with and without the extension, then repeat on a held-out case. Track coverage, unsubstantiated claims, reproducibility, review time and cost. Keep suggestions for improvement separate from changes to the skill itself.
