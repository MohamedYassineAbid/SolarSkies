# SolarSkies: project overview

> **Historical review, written on 10/12/2026 before any code existed.** The pipeline has since been built: see
> [README.md](README.md) for what exists and how to run and test it, and [plan.md](plan.md) for the task status.
> The gaps listed in §3.4 were resolved as follows: A1 one writer per table (`bronze/pv_live` is separate from
> `bronze/pv_hourly`); A2 separate live table, mapping pending daylight probe; A3 key `site_id + ts_utc`;
> A4 offsets committed after the Delta commit + MERGE; A5 Superset reads a read-only DuckDB snapshot;
> A6 Redpanda capped at 512 MB; A7 one automatic re-login.

**Contents**
1. [Summary](#1-summary)
2. [What is in the repository](#2-what-is-in-the-repository)
3. [Architect view](#3-architect-view)
4. [Developer view](#4-developer-view)
5. [Product manager view](#5-product-manager-view)
6. [Risks](#6-risks)
7. [Actions, by priority](#7-actions-by-priority)
8. [Open questions](#8-open-questions)

---

## 1. Summary

SolarSkies is a student **data lakehouse** for photovoltaic (PV) production. Historical hourly files (PV, weather, air quality) and a live Sungrow iSolarCloud REST feed land in **Delta Lake** tables on **SeaweedFS**. The data moves through **Bronze → Silver → Gold**, then **DuckDB** queries it and **Superset** shows it.

```mermaid
flowchart LR
    subgraph Sources
        api["iSolarCloud REST API<br/>live, every 5 min"]
        files["8 monthly files<br/>2026-01 .. 2026-08"]
    end
    subgraph Lakehouse["SeaweedFS S3 + Delta Lake"]
        B[(Bronze)] --> S[(Silver)] --> G[(Gold)]
        S --> Q[(Quarantine)]
    end
    api -->|poller → Redpanda → writer| B
    files -->|PyArrow batch loader| B
    G --> D[DuckDB SQL] --> SS[Superset]
```

| Perspective | Verdict |
|---|---|
| Architect | The design fits the brief and its constraints (no Java, no Spark, 8 GB). Five points are still unresolved. Two writers commit to Bronze at the same time. The live and historical data have different shapes. The MERGE key is not defined. Superset and DuckDB may conflict over file locks. Memory may run out on 8 GB. |
| Developer | Nothing to review yet: there is no code, git repo, dependency file or `docker-compose`. The docs disagree in a few places, and `.env` does not match `.env.example`. |
| Product | The goal is clear and every brief item maps to a task. The 6–8 business questions and the Gold marts are not written yet. The schedule is the main risk: 10 tasks in 5 days, and the stream path is blocked. |

---

## 2. What is in the repository

| File | Role | Notes |
|---|---|---|
| `plan.md` | Goal, brief checklist, tasks T0–T9, blockers | Source of truth for task order |
| `agent.md` | Rules for anyone (or any agent) working on the repo | Rule 1 still mentions an MQTT password and an RSA key, both dropped |
| `architecture.md` | Final architecture, components, the six demos, the reasons for each choice | Most up-to-date design doc |
| `docs/architecture.png` / `.excalidraw` | Architecture diagram with official logos | Matches `architecture.md` |
| `docs/logos/` | 8 tool logos used in the diagram | |
| `chat-export.md` | Transcript of the planning conversation | Holds personal context and local paths; **keep it out of the public repo** |
| `.env.example` | Variables for the Sungrow API and the poll interval | |
| `.env` | Local secrets (gitignored) | Holds one variable, `PASSWORDD`, which matches no name in `.env.example` |
| `.gitignore` | `.env`, `*.key`, `__pycache__/`, `.venv/`, `data/raw/` | Missing: `*.duckdb`, `superset_home/`, `.pytest_cache/` |

```mermaid
pie showData title Repository content (17 files)
    "Docs (md)" : 5
    "Diagram + logos" : 10
    "Env / git config" : 2
    "Code" : 0
```

---

## 3. Architect view

### 3.1 How it runs

```mermaid
flowchart TB
    subgraph Laptop["8 GB laptop"]
        subgraph Docker
            sw["SeaweedFS 4.48<br/>S3 :8333"]
            rp["Redpanda<br/>:9092"]
            ss["Superset<br/>:8088 + metadata DB"]
        end
        subgraph Python["Python 3.11–3.13 venv"]
            poll[poller]
            mbw[micro-batch writer]
            bl[batch loader]
            tr["transforms<br/>silver / gold"]
            gov[governance logs]
        end
    end
    ext["gateway.isolarcloud.com.hk"] <-->|HTTPS| poll
    poll --> rp --> mbw --> sw
    bl --> sw
    tr <--> sw
    ss -->|duckdb-engine| sw
```

### 3.2 Data flow and write modes

```mermaid
flowchart LR
    rp[[pv.raw]] -->|"APPEND<br/>_batch_id = stream-&lt;ts&gt;"| B
    f[monthly files] -->|"APPEND<br/>_batch_id = 2026-MM"| B
    B[(Bronze<br/>partition: _batch_id)] -->|"new batches only"| R{5+ rules}
    R -->|pass| S[("Silver<br/>MERGE on technical id")]
    R -->|fail + reason| Q[(Quarantine)]
    S -->|"overwrite by partition<br/>(date / month)"| G[(Gold marts)]
    B -.-> L{{lineage log}}
    R -.-> QL{{quality log}}
    G -.-> C{{catalog}}
```

### 3.3 Strengths
- **Fits the constraints.** Redpanda keeps a Kafka-style stream without a JVM. Superset is Python. SeaweedFS and Delta are required by the brief.
- **Idempotent by design.** Bronze is append-only with `_batch_id`, Silver MERGEs on a technical id, and Gold overwrites by partition. Each stage can be replayed safely.
- **The demos use the real data.** `PV_imputed` in the after-AYS files gives schema evolution. Stream micro-batches create many small files, which gives OPTIMIZE something real to compact.
- **The plan names a test for every task.**

### 3.4 Design gaps to close before writing code

| # | Gap | Why it matters | Suggestion |
|---|---|---|---|
| A1 | **Two writers on Bronze.** The stream writer and the batch loader both APPEND. | Delta on S3 needs a safe commit. Without one, two writers committing at once can lose a commit. | Check whether delta-rs supports conditional put on SeaweedFS. If it does not, run only one writer at a time (batch first, then stream), or give the stream its own `bronze_stream` table. |
| A2 | **The live and historical data have different shapes.** Live data is 5-minute inverter readings with no weather. History is hourly PV + weather + air quality. | Silver needs one schema. The "weather vs production" mart can only use batch rows. | Write two Bronze schemas → one Silver `pv_hourly` (resample live data to the hour) + `weather_hourly`. Write the column mapping down in T1. |
| A3 | **The MERGE key is not defined.** | Replays create duplicates if the key is wrong. | `site_id + timestamp_utc + source`, with timestamps normalized to UTC (Sfax is UTC+1). |
| A4 | **Stream delivery guarantee.** | If the writer crashes after the Delta commit but before the Kafka offset commit, the batch is written twice. | Commit offsets *after* the Delta commit, and rely on the Silver MERGE to dedupe. Optionally store the offset in the Delta commit metadata. |
| A5 | **Superset ↔ DuckDB.** | A `.duckdb` file allows one writer. Superset holding it open can block the pipeline. | Have Superset open DuckDB **read-only**, with views over Gold via the `delta` + `httpfs` extensions. Do not copy data into DuckDB. |
| A6 | **Memory.** | SeaweedFS + Redpanda + Superset (+ its metadata DB) + Python may not fit in 8 GB. | Run Redpanda in `--mode dev-container --smp 1 --memory 512M`. Give Superset SQLite metadata. Measure in T0. |
| A7 | **Token expiry, rate limits.** | The poller stops silently when its token expires. | Retry with backoff, log in again on an auth error code, write a heartbeat log. This is `test_token_refresh`. |

### 3.5 Live API flow (from `architecture.md`)

```mermaid
sequenceDiagram
    participant P as Poller
    participant A as iSolarCloud
    participant R as Redpanda
    participant W as Writer
    participant B as Bronze (Delta)
    P->>A: login (appkey, account) → token
    P->>A: getPowerStationList / getDeviceList → ps_key
    loop every SUNGROW_POLL_SECONDS
        P->>A: getPVInverterRealTimeData
        alt token expired
            P->>A: login again
        end
        P->>R: produce pv.raw (key = ps_key)
    end
    loop every N min
        W->>R: poll records
        W->>B: APPEND micro-batch (_batch_id)
        W->>R: commit offsets (after Delta commit)
    end
```

---

## 4. Developer view

### 4.1 Current state
- **No git repo.** Yet `agent.md` asks for a `git diff` secrets check, and T0 asks for a private repo.
- **No code, tests, `pyproject.toml`/`requirements.txt` or `docker-compose.yml`.**
- **The data is not in the project.** The before/after AYS zips stay outside the folder. `.gitignore` already expects `data/raw/`.
- **`script.py` is not here, and that is correct.** It held plain-text credentials. The plan says to rotate them.

### 4.2 Inconsistencies to fix

| Where | Issue | Fix |
|---|---|---|
| `.env` | Holds only `PASSWORDD`. The code will expect the `SUNGROW_*` names from `.env.example`. | Rename it and fill in the 4 credentials (after rotating them) |
| `agent.md` rule 1 | Mentions an "MQTT password, RSA key" | Change to "Sungrow appkey, access key, account password" |
| `plan.md` §3 | Redpanda is "to confirm", but `architecture.md` and the diagram already show it as final | Record the decision in `plan.md` |
| `architecture.md` §8 | Mentions `script.py`, which is not in the repo | Say "the reference script (not committed)" |
| `.gitignore` | Missing the DuckDB file, Superset home, pytest cache, `data/` | Add them |

### 4.3 Suggested layout

```mermaid
flowchart LR
    root["SolarSkies/"] --> dc[docker-compose.yml]
    root --> pp[pyproject.toml]
    root --> src["src/solarskies/"]
    root --> tests["tests/"]
    root --> demos["demos/demo_1..6.py"]
    root --> sql["sql/questions/*.sql"]
    root --> docs2["docs/"]
    src --> cfg["config.py — reads .env"]
    src --> io["storage.py — S3 options, table URIs"]
    src --> ing["ingest/ batch.py · poller.py · writer.py"]
    src --> tf["transform/ silver.py · rules.py · gold.py"]
    src --> gv["governance/ lineage.py · quality.py · catalog.py"]
```

Conventions worth fixing early:
- **One `storage_options` helper.** Every `DeltaTable` / `write_deltalake` call takes the same S3 endpoint, keys and `allow_http`. Keep them in one place.
- **Quality rules as data.** Store each rule as a list entry `(name, predicate SQL, reason)`. One parametrized pytest then covers all of them ("one test per rule").
- **Pin exact versions** (`deltalake==1.6.6`, `duckdb==2.0.0`, `pyarrow==26.0.1`) in a lock file. The brief fixes them.
- **Tests run offline.** Mock the API with `responses`, mock or containerize the broker, and use a session fixture that starts SeaweedFS and creates a fresh bucket per test.

### 4.4 Candidate Silver rules (5+ needed)

| Rule | Predicate | Delta demo link |
|---|---|---|
| `pv_non_negative` | `pv_power_w >= 0` | Also a CHECK constraint (demo 4) |
| `timestamp_present` | `ts IS NOT NULL` and inside the batch month | |
| `no_night_production` | `NOT (irradiance = 0 AND pv_power_w > threshold)` | |
| `pv_below_capacity` | `pv_power_w <= kWp * 1.1 * 1000` | |
| `weather_in_range` | temperature −20..60 °C, humidity 0..100 % | |
| `unique_key` | one row per `site_id + ts` | Covered by the MERGE |

---

## 5. Product manager view

### 5.1 Goal
> *How can SolarSkies decide on PV production from live and historical data, reliably, versioned and auditable?*

Users: the plant operator, who needs yield and anomalies, and the grader, who needs every brief item shown and tested.

### 5.2 Coverage of the brief

```mermaid
flowchart LR
    subgraph Brief
        b1[3+ batches + schema change]
        b2[Bronze / Silver / Gold]
        b3[5+ rules + quarantine]
        b4[3+ Gold marts]
        b5[6 Delta demos]
        b6[Governance]
        b7[Install PDF · slides · video]
    end
    b1 --> T1 & T2
    b2 --> T2 & T4 & T5
    b3 --> T4
    b4 --> T5
    b5 --> T6
    b6 --> T7
    b7 --> T9
    extra["Extras: stream T3,<br/>Superset T8"]:::x
    classDef x fill:#fff3cd,stroke:#d4a106
```

The **stream path and Superset are extras.** The brief asks for batches, loaded incrementally. Both extras add value, but they also add risk.

### 5.3 The analytics layer is not written yet

The plan promises "6–8 business questions" and "3+ marts", but none are listed. Suggested set:

| Mart | Grain | Questions it answers |
|---|---|---|
| `gold_daily_yield` | site × day | Q1 Daily and monthly energy (kWh)? Q2 Best and worst days of each month? |
| `gold_weather_vs_pv` | site × hour | Q3 How much does cloud cover / irradiance explain output? Q4 Does high temperature reduce output? Q5 Does air quality (PM) affect output? |
| `gold_performance_ratio` | site × month | Q6 Monthly performance ratio vs the expected value? Q7 How many hours were imputed or quarantined, as a data reliability score? |
| `gold_live_status` *(optional)* | site × 5 min | Q8 Is today's live output on track compared with the same hour in past months? |

Each dashboard in Superset should answer one of these questions.

### 5.4 Schedule (critical path)

```mermaid
gantt
    title Path to 15/12/2026
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Batch (unblocked)
    T0 Setup + git + compose     :t0, 2026-12-10, 1d
    T1 Data dictionary           :t1, after t0, 1d
    T2 Bronze batch              :t2, 2026-12-11, 1d
    T4 Silver + quality          :t4, 2026-12-12, 1d
    T5 Gold marts                :t5, 2026-12-12, 1d
    T6 Six demos                 :t6, 2026-12-13, 1d
    T7 Governance                :t7, 2026-12-13, 1d
    T8 SQL + Superset            :t8, 2026-12-14, 1d
    T9 PDF, slides, video        :crit, t9, 2026-12-14, 2d
    section Stream (blocked)
    Rotate creds, get ps_key     :crit, b1, 2026-12-10, 1d
    T3 Poller → Redpanda → Bronze :t3, 2026-12-11, 2d
```

Recommendation: with two people, **one person builds the batch path end to end while the other does T3**. If T3 is not green by **13/12**, fall back to "poller writes micro-batches straight to Bronze" (the fallback already named in `plan.md`) and drop Redpanda.

---

## 6. Risks

```mermaid
quadrantChart
    title Risks: likelihood vs impact
    x-axis Low likelihood --> High likelihood
    y-axis Low impact --> High impact
    quadrant-1 Act now
    quadrant-2 Watch
    quadrant-3 Accept
    quadrant-4 Mitigate
    Schedule overrun: [0.85, 0.9]
    Stream blocked by creds: [0.7, 0.55]
    Concurrent Delta commits: [0.5, 0.7]
    8 GB memory limit: [0.55, 0.5]
    Live vs batch schema mismatch: [0.8, 0.6]
    Leaked creds reused: [0.3, 0.85]
    Superset setup time: [0.6, 0.35]
```

---

## 7. Actions, by priority

| # | Action | Owner | Unblocks |
|---|---|---|---|
| 1 | Rotate the leaked Sungrow key and password, then fill `.env` with the `SUNGROW_*` names | team | T3 |
| 2 | `git init` a private repo; keep `chat-export.md` and `.env` out of it | team | T0, agent.md rule |
| 3 | Write `docker-compose.yml` (SeaweedFS, Redpanda, Superset) and measure memory | dev | T0, A6 |
| 4 | Copy the after-AYS files into `data/raw/` and write the data dictionary, including the live→Silver mapping | dev | T1, A2 |
| 5 | Fix the MERGE key (A3) and the Bronze writer strategy (A1) in `plan.md` | architect | T2–T4 |
| 6 | Write the 6–8 questions and the marts (§5.3) into `plan.md` | PM | T5, T8 |
| 7 | Confirm Redpanda, set the fallback date (13/12) | team | T3 |
| 8 | Fix the doc inconsistencies (§4.2) | dev | |

## 8. Open questions

1. Does the professor count the live API as a "real batch"? Or must all 3+ batches come from the files?
2. Does delta-rs get safe concurrent commits on SeaweedFS, or should writes be serialized?
3. Which inverter point ids will be polled, and how do they map to the historical `PV` column (units, W vs kW)?
4. Should Silver keep the AYS-imputed values, mark them with `PV_imputed`, or exclude them from the performance ratio?
5. What plant capacity (kWp) should the performance ratio and the `pv_below_capacity` rule use?
6. Is Superset needed in the final video, or are DuckDB query results enough if time runs short?
7. Who on the team owns which tasks? `plan.md` has no owner column.
