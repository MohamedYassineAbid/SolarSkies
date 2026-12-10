# SolarSkies: plan

Deadline: **15/12/2026** · Team: 2 · Stack: SeaweedFS, Delta (deltalake 1.6.6), DuckDB 2.0.0, PyArrow 26.0.1, Python 3.11–3.13, Redpanda, Apache Superset

![Architecture](docs/architecture.png)

## 1. Goal

```mermaid
flowchart LR
    A[iSolarCloud OpenAPI<br/>REST poll] --> S[Stream path]
    B[Monthly files<br/>2026-01..08] --> T[Batch path]
    S --> L[(Bronze)]
    T --> L
    L --> M[(Silver)]
    M --> G[(Gold)]
    G --> Q[DuckDB SQL<br/>6-8 questions]
    Q --> D[Superset<br/>dashboards]
```

Question: *How can SolarSkies decide on PV production from live and historical data, reliably, versioned and auditable?*

## 2. Brief check

```mermaid
mindmap
  root((Brief))
    Batch
      3+ monthly batches
      APPEND / MERGE
    Stream
      live REST poll, every 5 min
      micro-batch to bronze
    Layers
      bronze by _batch_id
      silver 5+ rules, quarantine
      gold 3+ marts, overwrite by partition
    Demos x6
      schema evolution
      MERGE correction + audit
      GDPR erasure + VACUUM
      CHECK constraint
      history
      OPTIMIZE + Z-order
    Deliverables
      install PDF 4-8 p
      slides 15-20
      video 5 min
    Dashboards
      Superset on DuckDB
```

## 3. Architecture

```mermaid
flowchart LR
    api["iSolarCloud OpenAPI<br/>gateway.isolarcloud.com.hk"] -->|"login, then poll real-time data"| prod["Poller<br/>Python requests"]
    prod -->|"topic pv.raw"| rp[["Redpanda"]]
    rp -->|micro-batch, APPEND| bronze
    files["Monthly CSV/xlsx"] -->|batch load| bronze
    bronze[("Bronze<br/>Delta")] -->|MERGE, new rows only| silver[("Silver<br/>+ quarantine")]
    silver -->|overwrite by partition| gold[("Gold<br/>3+ marts")]
    gold --> duck["DuckDB"]
    duck --> sup["Superset<br/>dashboards"]
    silver -.-> qlog{{"quality log"}}
    bronze -.-> lin{{"lineage log"}}
    gold -.-> cat{{"catalog"}}
```

**Open decision:** Kafka is in the brief's image but **not** in the brief. Kafka needs Java, and the brief rules Java out. Pick one:

| Option | Fit | Decision |
|---|---|---|
| Redpanda (Kafka API, no JVM) | stream story kept, brief respected | **chosen in the diagram, to confirm** |
| Micro-batch poller only | simplest | fallback |
| Kafka | breaks "no Java" | only with written OK from professor |

**Decisions (10/12):**
- Live source is the iSolarCloud **OpenAPI (REST)**, as in `script.py`: login → token → `getPowerStationList` → `getDeviceList` → `getPVInverterRealTimeData`. MQTT is dropped, and with it the RSA key, the topic format and the decryption steps.
- **Apache Superset** is added for dashboards. It reads DuckDB through `duckdb-engine`. It is Python, so the no-Java rule holds.

## 4. Tasks (each one ends with a test suite)

```mermaid
flowchart TD
    T0[T0 Setup] --> T1[T1 Data dictionary]
    T1 --> T2[T2 Bronze batch]
    T1 --> T3[T3 Stream ingest]
    T2 --> T4[T4 Silver + quality]
    T3 --> T4
    T4 --> T5[T5 Gold marts]
    T5 --> T6[T6 Six demos]
    T4 --> T7[T7 Governance]
    T5 --> T8[T8 Analysis]
    T6 --> T9[T9 Deliverables]
    T7 --> T9
    T8 --> T9
```

| # | Task | Done when | Test suite |
|---|---|---|---|
| T0 | Setup: venv, SeaweedFS in Docker, `.env.example`, private repo | S3 put/get works | `test_s3_roundtrip` |
| T1 | Data: pick source (after AYS FINAL), dictionary, 8 monthly batches | row counts and schema match | `test_schema`, `test_counts` |
| T2 | Bronze: batch load, `_source_file`, `_ingested_at`, `_batch_id` | reload is idempotent | `test_bronze_idempotent` |
| T3 | Stream: REST poller → Redpanda → bronze micro-batches | replay adds 0 duplicates, expired token renews | `test_stream_replay` (mock API + broker), `test_token_refresh` |
| T4 | Silver: 5+ rules, quarantine, MERGE on technical id | bad rows quarantined, MERGE repeatable | one test per rule, `test_merge` |
| T5 | Gold: 3+ marts, overwrite by partition | totals equal silver | `test_gold_reconcile` |
| T6 | Six demos, one script each | each asserts its expected result | `test_demo_1` … `test_demo_6` |
| T7 | Quality log, lineage log, auto catalog | every table listed | `test_catalog_complete` |
| T8 | 6–8 SQL questions + Superset dashboard on DuckDB | results match expected, dashboard loads | `test_questions`, `test_superset_health` |
| T9 | Install PDF, slides, video | checklist passes | manual review |

## 5. Status (10/12)

| # | State |
|---|---|
| T0 | ✅ done: git repo, `docker-compose.yml` (SeaweedFS 4.48), Python 3.13 venv via uv, pinned stack. `test_s3_roundtrip` 3/3 pass |
| T1 | ✅ done: `sources.py` (typed reader, batches 01–06 from before-AYS, 07–08 from after-AYS), `docs/data-dictionary.md`. `test_schema`, `test_counts` + 4 more: 20/20 pass |
| T2 | ✅ done: `bronze.py` → `s3://solarskies/bronze/pv_hourly`, 5,832 rows, 8 partitions by `_batch_id`, versions 0–7. Reload skips (idempotent), `--force` replaces one partition, `PV_imputed` merged in at v6. 6/6 tests pass |
| T4 | ✅ done: `silver.py` → `silver/pv_hourly` (5,731 rows, by month) + `silver/quarantine` (101 rows). 7 rules (61 daylight PV missing, 36 V×I inconsistent, 3 rain, 1 PV without sun). MERGE on `site_id + ts_utc`, new rows only; incremental by batch. Night/low-light PV filled with 0 and flagged; hourly rain derived. 20/20 tests pass |
| T5 | ✅ done: `gold.py` → `gold/daily_yield` (243 rows), `gold/weather_vs_pv` (80), `gold/performance_ratio` (8), DuckDB SQL, overwrite by `month` partition. 4/4 tests pass (reconcile with Silver, one row per day, PR range, single-month overwrite) |
| T6 | ✅ done: `python -m solarskies.demos [1-6]`, one script each under `demos/`, each on its own table in `demo/`. 1 schema evolution (SchemaMismatchError without merge), 2 MERGE correction with reason/ticket in history, 3 GDPR DELETE + VACUUM (v0 unreadable after), 4 CHECK `pv_total_w >= 0` rejects −5, 5 history + time travel by version/timestamp + RESTORE, 6 Z-order 32 → 3 files, same data. `test_demo_1…6` pass |
| T7 | ✅ done: `governance.py` → `governance/lineage` (one row per write: source@version → target@version, batches), `governance/quality` (batch × rule: checked, failed, %), `governance/catalog` + `docs/catalog.md` (every table, schema, version, constraints). `python -m solarskies.pipeline [--reset]` runs everything. 3/3 tests pass |
| T8 | ✅ done: 8 questions (`sql/questions/`, answers in `docs/questions.md`), DuckDB snapshot `data/solarskies.duckdb`, Superset dashboard (7 charts) built by `solarskies.dashboard`. `test_questions`, `test_superset_health` + 7 more pass |
| T9 | 🟡 install guide PDF (6 pages) ✅, slides source (Marp, 20 slides) ✅, video script ✅. **Left:** export slides to PDF, record the 5-min video |
| T3 | ✅ done: `stream/` poller → Redpanda `pv.raw` → writer → `bronze/pv_live` (MERGE on `ps_key + device_time`, offsets after commit). Ran end to end on the real API: 1 row, replay +0. `test_token_refresh`, `test_stream_replay` + 5 more pass. **Left:** map `pNN` points in daylight (`scripts/map_points.py`), then a Silver step for live rows |
| others | not started |

**Decisions (10/12, implementation start):**
- The batch path (T0–T2, T4–T8) starts now. Section 6 blocks only the stream (T3).
- Python 3.13 via `uv`; the machine has only 3.14, outside the brief's 3.11–3.13.
- Delta on SeaweedFS uses `AWS_S3_ALLOW_UNSAFE_RENAME`, so **only one writer per table at a time**. The batch loader and the stream writer must not commit to Bronze concurrently.
- Batches 2026-01..06 come from the before-AYS files (schema v1), 07..08 from after-AYS (v2, + `PV_imputed`). Values are identical for Jan–Jun, so demo 1 gets a real schema change. The August xlsx is not used (Excel turned decimals into dates).
- **Probe (10/12, 22:30):** login OK. One plant `ps_id 1730443` (1 kWp, GMT+1). One device: Sungrow S1000S-L **microinverter**, device type 55, `ps_key 1730443_55_1_1`. `getPVInverterRealTimeData` returns all points `p10…p304` (null at night, device offline after sunset); `getOpenPointInfo` has no catalog for type 55, so the points are mapped by matching daylight values to `PV1_*` / `PV2_*`.
- **Redpanda confirmed (D1)**, with the fallback below.
- **PR is computed against horizontal radiation (`pr_ghi`)**: the station's sensor is flat, the panels are tilted. Result: 1.69 in January → 0.78 in June. A true plane-of-array PR needs the **panel tilt and azimuth** (open question). Early finding: at 600–800 W/m², output per W/m² drops ~15 % from <20 °C to 30–40 °C. 2026-04-04 produced 0 kWh (outage?).
- Fallback if T3 is not green by **13/12**: the poller writes micro-batches straight to Bronze, with no Redpanda.

## 6. Blockers

```mermaid
flowchart LR
    B1["🟡 creds in .env<br/>rotate: they were in plain text"] --> GO
    B2["🟡 ps_key = 1730443_55_1_1<br/>point ids: map in daylight"] --> GO
    D1["✅ Redpanda confirmed"] --> GO
    GO((start build))
```

Credentials go in `.env` only. They are never committed.
