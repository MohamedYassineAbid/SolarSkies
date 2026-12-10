# SolarSkies: 5-minute video script

Record the terminal (and the browser for Superset) at a readable font size. Times are targets.

| Time | Show | Say |
|---|---|---|
| 0:00–0:30 | `docs/architecture.png` | The question, the two inputs (8 monthly files, live iSolarCloud API), the stack, and "no Java, no Spark". |
| 0:30–1:15 | `uv run python -m solarskies.pipeline --reset` | Bronze: one partition per batch. Silver: 7 rules, 101 rows quarantined, MERGE on the technical id. Gold: 3 marts overwritten by month. |
| 1:15–1:30 | `uv run python -m solarskies.pipeline` (again) | Every batch skipped, no new version: the pipeline is idempotent. |
| 1:30–3:15 | `uv run python -m solarskies.demos 1` … `6` (about 17 s each) | Read out the line that proves each demo: SchemaMismatchError then the merged column; the MERGE reason in the history; v0 unreadable after VACUUM; the rejected −5 W row; RESTORE; 32 → 3 files. |
| 3:15–3:45 | `docs/catalog.md` and the lineage one-liner from README §4 | Every table with its version; lineage from file to Gold with versions. |
| 3:45–4:30 | Superset dashboard | Monthly energy, outage days, rain effect, PR by month and why it exceeds 1 in winter. |
| 4:30–4:50 | `uv run python -m solarskies.stream.poller --once` then `writer --once` (daylight) | Live reading → Redpanda → bronze/pv_live; replay adds nothing. |
| 4:50–5:00 | `uv run pytest` summary line | Every task ends with a passing test suite. |
