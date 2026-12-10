# agent.md: rules for any agent working on SolarSkies

## Read first
- `plan.md`: goal, tasks, blockers. Follow the task order.

## Hard rules
1. **No secrets in git.** Sungrow appkey, access key, account password and S3 keys go in `.env` (gitignored). Never print them, never log them.
2. **No build before blockers clear.** Do not call the live API or write pipeline code until `plan.md` section 6 is green (stream only; batch work may proceed).
3. **Stack is fixed.** SeaweedFS, deltalake 1.6.6, DuckDB 2.0.0, PyArrow 26.0.1. No Spark or Java on infra. Anything else needs a written decision in `plan.md`.
4. **One task at a time.** Each task ends with its test suite passing. No task is done without it.
5. **Batch and stream are both required.** Stream writes micro-batches; batch loads monthly files. Both land in bronze with `_batch_id`.

## Working style
- Short, direct answers. Diagrams over prose.
- Edit `plan.md` when a decision changes. Do not leave stale tasks.
- Test first where possible. Report failing tests with their output.

## Done means
- Tests for the task pass.
- `plan.md` status updated.
- No secrets in the diff (`git diff` checked).
