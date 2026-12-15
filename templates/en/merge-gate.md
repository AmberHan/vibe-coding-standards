# Review before merging

[简体中文](../merge-gate.md) · [Task specification](task-spec.md)

## Automated checks

- [ ] All verification commands in the specification ran and passed. Confirm lint, type checks and relevant tests individually.
- [ ] The secret scan reported no findings.
- [ ] The dependency audit reported no new high-severity issues.
- [ ] The changed files match the approved scope.
- [ ] No failing test was skipped, removed or weakened.

## Review

- [ ] The [change review](../change-review.md) records a reproducible check for the critical assumption and identifies open questions.
- [ ] The diff meets each acceptance criterion.
- [ ] The change is small enough for line-by-line review. Split changes larger than roughly 100 lines.
- [ ] A reviewer can explain the change and its failure modes.
- [ ] Rollback triggers, steps and recovery checks are clear.
- [ ] A second reviewer or a different model examined high-risk changes. A human signs off on the final decision.
- [ ] Skipped checks and unresolved risks are documented. Hold the merge if a required check failed or did not run.

## Sign-off

- Reviewer
- Specification link
- Verification commands and results
- Merge decision and rationale
