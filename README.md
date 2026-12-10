# SolarSkies: PV data lakehouse (batch + stream)

Hourly PV, weather and air-quality data from a 1 kWp plant in Sfax (Jan–Aug 2026), plus the live
Sungrow iSolarCloud feed, in a **Delta Lake** on **SeaweedFS**, refined **Bronze → Silver → Gold**,
queried with **DuckDB** and shown in **Superset**. 100 % open source, no Java, no Spark.

![Architecture](docs/architecture.png)

| Doc | What |
|---|---|
| [plan.md](plan.md) | Tasks T0–T9, status, decisions, open questions |
| [architecture.md](architecture.md) | Components and the reasons for each choice |
| [docs/data-dictionary.md](docs/data-dictionary.md) | Every source column, units, profile, Silver rules |
| [docs/questions.md](docs/questions.md) | The 8 business questions and their answers (generated) |
| [docs/catalog.md](docs/catalog.md) | Every Delta table, version, rows, schema (generated) |
| [docs/install-guide.md](docs/install-guide.md) | Step-by-step install guide (source of the PDF) |

## 1. What is built

```mermaid
flowchart LR
    api["iSolarCloud REST"] -->|"poller<br/>every 5 min"| rp[["Redpanda<br/>pv.raw"]]
    rp -->|"writer<br/>MERGE new readings"| live[("bronze/pv_live")]
    files["8 monthly CSV"] -->|"bronze.py<br/>APPEND by _batch_id"| bronze[("bronze/pv_hourly")]
    bronze -->|"silver.py<br/>7 rules, MERGE"| silver[("silver/pv_hourly")]
    silver -.->|rule fails| q[("silver/quarantine")]
    silver -->|"gold.py<br/>overwrite by month"| gold[("gold/ x3")]
    gold -->|analysis.py| duck["DuckDB file<br/>8 questions"]
    duck --> sup["Superset<br/>dashboard"]
    bronze & silver & gold -.-> gov{{"governance/<br/>lineage · quality · catalog"}}
```

| Step | Module | Output |
|---|---|---|
| Batch → Bronze | `src/solarskies/bronze.py` | `bronze/pv_hourly`: 5,832 rows, 8 partitions (`_batch_id`), idempotent reload |
| Bronze → Silver | `src/solarskies/silver.py` | `silver/pv_hourly` 5,731 rows + `silver/quarantine` 101 rows, MERGE on `site_id + ts_utc` |
| Silver → Gold | `src/solarskies/gold.py` | `daily_yield` (243), `weather_vs_pv` (80), `performance_ratio` (8), overwrite by `month` |
| Governance | `src/solarskies/governance.py` | `governance/lineage`, `governance/quality`, `governance/catalog` |
| Whole batch pipeline | `src/solarskies/pipeline.py` | runs the four steps above |
| Delta demos | `src/solarskies/demos/` | 6 scripts, one table each under `demo/` |
| Questions | `sql/questions/*.sql`, `analysis.py` | `data/solarskies.duckdb` + `docs/questions.md` |
| Dashboard | `src/solarskies/dashboard.py` | Superset database, datasets, 7 charts, 1 dashboard |
| Stream | `src/solarskies/stream/` | poller → Redpanda `pv.raw` → writer → `bronze/pv_live` |

![Dashboard](docs/dashboard.png)

## 2. Install (once)

Needs Docker and [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`).

```bash
cp .env.example .env            # then fill in the values (never commit .env)
uv sync                         # Python 3.13 venv with the pinned stack
docker compose up -d            # SeaweedFS (S3 on 127.0.0.1:8333)
```

Put the source files in `data/raw/before_ays/` and `data/raw/after_ays/` (`merged_2026-01.csv` …
`merged_2026-08.csv`). `data/` is gitignored.

## 3. Run

```bash
uv run python -m solarskies.pipeline --reset   # Bronze -> Silver -> Gold -> catalog (from zero)
uv run python -m solarskies.pipeline           # again: every batch is skipped, nothing changes
uv run python -m solarskies.demos              # the six Delta demos (or: ... demos 3)
uv run python -m solarskies.analysis           # 8 questions -> docs/questions.md + data/solarskies.duckdb

# dashboard
docker compose --profile dashboard up -d --build
uv run python -m solarskies.dashboard          # prints the dashboard URL; login admin / SUPERSET_ADMIN_PASSWORD

# stream (live data; daylight hours only, the microinverter is offline at night)
docker compose --profile stream up -d
uv run python -m solarskies.stream.poller      # every 5 min; --once for a single poll
uv run python -m solarskies.stream.writer      # micro-batch every 5 min; --once for one batch
```

## 4. Test

```bash
uv run pytest                    # everything (SeaweedFS must be running)
uv run pytest -m "not infra"     # pure tests only, no Docker needed
uv run pytest tests/test_demos.py -v
```

| Task | Test file | What it proves |
|---|---|---|
| T0 | `test_s3_roundtrip.py` | S3 put/get and a Delta table work on SeaweedFS; keys never in logs |
| T1 | `test_sources.py` | each batch has the exact schema, one row per hour, no gaps |
| T2 | `test_bronze.py` | 5,832 rows, 8 partitions, reload adds nothing, `--force` replaces one partition, schema evolution |
| T3 | `test_stream.py` | token renewal, only new readings published, topic replay adds 0 rows, no offset commit on failure |
| T4 | `test_silver_rules.py`, `test_silver.py` | one test per rule; Silver + Quarantine = Bronze; MERGE replay inserts nothing; incremental |
| T5 | `test_gold.py` | Gold totals = Silver; one row per day; one-month overwrite leaves other months untouched |
| T6 | `test_demos.py` | `test_demo_1` … `test_demo_6`, each asserts its result |
| T7 | `test_governance.py` | lineage covers every step; quality = 8 batches × 7 rules; catalog lists every table |
| T8 | `test_analysis.py`, `test_superset.py` | question answers; DuckDB snapshot; Superset health, database, charts |

Tests write only under `s3://solarskies/_test/` and delete it at the end; the real tables are untouched.

### Check by hand

| What | How |
|---|---|
| Idempotent batch load | run `pipeline` twice: second run says `skipped` for every batch, versions unchanged |
| Tables in the lake | `uv run python -m solarskies.governance` (prints every Delta table, its version and rows; rewrites `docs/catalog.md`) |
| Quarantine reasons | `docs/catalog.md`, or DuckDB on `silver_pv_hourly` / Superset SQL Lab |
| Lineage | `uv run python -c "from deltalake import DeltaTable; from solarskies.config import s3_settings as s; x=s(); print(DeltaTable(x.table_uri('governance','lineage'), storage_options=x.storage_options).to_pandas()[['step','source_table','source_version','target_table','target_version','rows']])"` |
| Live API works | `uv run python scripts/sungrow_probe.py` (login + plant list) |
| Dashboard | http://127.0.0.1:8088 → Dashboards → *SolarSkies: PV production* |

## 5. Security

Secrets live only in `.env` (gitignored, mode 600): Sungrow appkey/access key/account, S3 keys,
Superset secret. Nothing prints them; `S3Settings` and `SungrowSettings` hide them in `repr`.
**Rotate the Sungrow credentials**: they were stored in plain text in an earlier script.
