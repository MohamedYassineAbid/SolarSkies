---
marp: true
paginate: true
title: "SolarSkies: PV data lakehouse"
---

# SolarSkies
## A PV data lakehouse: batch + stream
SeaweedFS · Delta Lake · DuckDB · Redpanda · Superset

1 kWp plant, Faculty of Sciences Sfax · Jan–Aug 2026

---

## The question

> How can we monitor and explain the plant's production from live and historical data,
> **reliably, versioned and auditable**?

- 5,832 hourly rows: PV (2 inputs), weather, air quality
- Live feed: Sungrow iSolarCloud OpenAPI, every 5 min

---

## Architecture

![w:1100](architecture.png)

---

## Stack and constraints

| Need | Tool |
|---|---|
| S3 storage | SeaweedFS 4.48 |
| ACID tables | Delta Lake (`deltalake` 1.6.6) |
| SQL | DuckDB 2.0.0 |
| Stream | Redpanda (Kafka API, **no JVM**) |
| Dashboards | Superset + duckdb-engine |

100 % open source · 8 GB laptop · no Java, no Spark

---

## The data, profiled first

- 8 files, one row per hour, **no gaps, no duplicates**
- PV empty 43 % of the time: night (inverter off) → filled with 0, flagged
- `Rain_mm` is a **running total per rain event**, not per hour → hourly rain derived
- The August `.xlsx` is corrupted: Excel turned ~1,800 decimals into dates → CSV only

---

## Bronze: append by batch

```python
write_deltalake(uri, data, mode="append", partition_by=["_batch_id"],
                schema_mode="merge", storage_options=opts)
```

- `_batch_id`, `_source_file`, `_ingested_at`, `_schema_version`
- Reload a batch → **skipped** (idempotent); `--force` replaces one partition
- 8 batches → versions 0–7

---

## Silver: 7 quality rules, as data

```python
Rule("pv_missing_daylight", "pv_total_w IS NULL", "PV missing while radiation > 50 W/m2"),
Rule("pv_power_inconsistent",
     "abs(pv1_voltage_v * pv1_current_a - pv1_power_w) / greatest(pv1_power_w, 20) > 0.10 ...", ...),
```

5,731 rows to Silver · **101 to Quarantine** with the failed rule names

---

## Silver: MERGE, new rows only

```python
dt.merge(source=data, predicate="t.site_id = s.site_id AND t.ts_utc = s.ts_utc",
         source_alias="s", target_alias="t").when_not_matched_insert_all().execute()
```

- Incremental: only Bronze batches not processed yet
- Replay → 0 rows inserted, no new version

---

## Gold: 3 marts, overwrite by partition

| Mart | Grain |
|---|---|
| `daily_yield` | day: kWh, peak, insolation, outage flag |
| `weather_vs_pv` | month × radiation band × temperature band |
| `performance_ratio` | month: PR, availability, quality counts |

```python
write_deltalake(uri, part, mode="overwrite", predicate=f"month = '{month}'", ...)
```

---

## Demo 1: schema evolution

Batch 2026-07 brings `PV_imputed`

- without `schema_mode="merge"` → `SchemaMismatchError`
- with it → column added, June rows read `null` (720/720)

## Demo 2: MERGE correction + audit

477.5 W → 429.8 W · history: `MERGE`, reason, ticket · version 0 keeps the old value

---

## Demo 3: GDPR erasure + VACUUM

`DELETE` one day (24 rows) → still readable in version 0 → `VACUUM` retention 0 h → version 0 gone

## Demo 4: CHECK constraint

```python
dt.alter.add_constraint({"pv_total_non_negative": "pv_total_w >= 0"})
```
A −5 W row is rejected, no new version

---

## Demo 5: time travel · Demo 6: Z-order

- Read by version and by timestamp, then `RESTORE` to v0
- 30 micro-batches → 32 small files → `z_order(["ts_utc", "solar_radiation_wm2"])` → **3 files**, same data

---

## Stream path

1. **Poller** logs in once, keeps the token, logs in again once if it expires
2. Every 5 min: `getPVInverterRealTimeData` → publish to **Redpanda `pv.raw`** only if `device_time` is new
3. **Writer** takes a micro-batch → `MERGE` new `(ps_key, device_time)` into `bronze/pv_live`
4. Kafka offsets committed **after** the Delta commit → replay adds 0 rows

---

## Governance

- **Lineage**: every write, `source@version → target@version`, batches, rows
- **Quality log**: batch × rule, checked / failed / %
- **Catalog**: every table, schema, version, constraints → `docs/catalog.md`

---

## What the data says (1/2)

- **101–147 kWh per month**, 3.3–4.8 kWh/kWp/day
- **Rainy days: −19 %** vs. the month's median
- **4 full-day inverter outages** (24–25 Feb, 4–5 Apr): sun, no PV
- Availability: 90 % in February, 92.5 % in April, ≥ 98 % otherwise

---

## What the data says (2/2)

- PR vs horizontal radiation: **1.69 in January → 0.78 in June**
  → the sensor is flat, the panels are tilted: a true PR needs tilt and azimuth
- Heat: about −3 % at 600–800 W/m² from 20–30 °C to 30–40 °C (once the season is removed)
- Dust (PM10): no measurable effect

---

## Dashboard

Superset reads a **read-only DuckDB snapshot** of Gold: no lock between pipeline and dashboards.

7 charts: total energy, monthly energy, daily energy vs insolation, heat effect, outage days,
data reliability, PR by month.

---

## Tests: every task ends with a suite

80+ tests: schema & counts · Bronze idempotency · one per quality rule · MERGE replay ·
Gold reconciliation · `test_demo_1…6` · catalog completeness · questions · token refresh · stream replay

```bash
uv run pytest
```

---

## Limits and next steps

- Map the live points (`p24`, …) to `PV1/PV2` in daylight → Silver for the live table
- Panel tilt/azimuth → true plane-of-array PR
- Rotate the Sungrow credentials (were in plain text)
- Schedule the pipeline (cron) and the poller/writer (systemd or containers)
