"""Build the presentation (deliverable 2) as a PDF: docs/slides.pdf.

Part A (objectives and architecture), Part B (data and analysis scenarios), annexes (catalog, contribution
matrix, AI declaration). Numbers in the analysis slides come from docs/questions.md and the demo outputs; the
catalog annex is read live from governance/catalog, so SeaweedFS must be running.

    uv run --with playwright python scripts/slides/build.py
"""

from __future__ import annotations

import glob
import html
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "slides.pdf"
TEAM = ["Mohamed Yassine Abid", "Ahmed Bensalah"]
NAV = ["Context", "Architecture", "Choices", "Data", "Pipeline", "Scenarios", "Demos", "Governance"]
e = html.escape


def catalog_rows() -> list[tuple]:
    from deltalake import DeltaTable

    from solarskies.config import s3_settings
    s = s3_settings()
    t = DeltaTable(s.table_uri("governance", "catalog"), storage_options=s.storage_options).to_pyarrow_table()
    rows = [r for r in t.to_pylist() if r["layer"] in ("bronze", "silver", "gold", "governance")]
    import json
    return sorted((f"{r['layer']}/{r['name']}", r["version"], r["rows"], r["files"],
                   ", ".join(r["partition_columns"]) or "–", len(json.loads(r["columns"])),
                   r["last_operation"]) for r in rows)


def head(nav: str | None, kick: str, title: str) -> str:
    pills = "".join(f'<span class="pill{" on" if n == nav else ""}">{n}</span>' for n in NAV)
    return (f'<div class="mark"></div><div class="pills">{pills}</div><p class="kick">{kick}</p>'
            f'<h2>{title}</h2>')


def slide(body: str, n: int, cls: str = "") -> str:
    return f'<section class="{cls}">{body}<div class="foot"><span>SolarSkies · Projet Data Lakehouse · I3 Data Engineering</span><span>{n}</span></div></section>'


def cards(items, dark_last=False, cols=None) -> str:
    out = []
    for i, (k, b, s) in enumerate(items):
        d = " dark" if dark_last and i == len(items) - 1 else ""
        out.append(f'<div class="fc{d}"><p class="k">{k}</p><b>{b}</b><span>{s}</span></div>')
    style = f' style="grid-template-columns:repeat({cols or len(items)},1fr)"'
    return f'<div class="grid"{style}>{"".join(out)}</div>'


def table(header, rows, cls="t") -> str:
    th = "".join(f"<th>{h}</th>" for h in header)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><tr>{th}</tr>{tr}</table>'


def sql(path: str, lines: int = 12) -> str:
    text = (ROOT / "sql" / "questions" / path).read_text().splitlines()
    body = [x if len(x) <= 84 else x[:83] + "…" for x in text if not x.startswith("--")][:lines]
    return "<pre class='sql'>" + e("\n".join(body)) + ("\n…" if len(text) > lines else "") + "</pre>"


def scenario(q: str, title: str, file: str, result: str, interp: str, limit: str, n_sql: int = 10) -> str:
    return (f'<div class="sc"><p class="k">{q} · QUESTION</p><b class="q">{title}</b>'
            f'{sql(file, n_sql)}<div class="sc2"><div class="res">{result}</div>'
            f'<div><p class="interp">{interp}</p><p class="lim">Limit: {limit}</p></div></div></div>')


def out(text: str) -> str:
    return "<pre class='out'>" + e(text.strip("\n")) + "</pre>"


def slides() -> list[str]:
    S = []
    team = "".join(f'<div class="member"><div class="ring">{t.split()[0][0] + t.split()[-1][0]}</div><b>{t}</b></div>'
                   for t in TEAM)
    S.append(f"""<div class="blob b1"></div><div class="blob b3"></div><div class="mark"></div>
      <div class="tagrow"><span class="tagp solid">SOLARSKIES</span><span class="tagp">I3 Data Engineering</span>
      <span class="tagp">Projet Data Lakehouse · 15/12/2026</span></div>
      <h1 class="hero">SOLARSKIES</h1><p class="sub">A data lakehouse for a solar plant in Sfax</p>
      <p class="desc">Eight months of hourly PV, weather and air-quality data, plus a live inverter feed, turned into
      versioned, quality-checked Delta tables and business answers. 100 % open source, no Java, no Spark.</p>
      <div class="team">{team}</div><p class="by">Faculty of Sciences of Sfax</p>""")

    steps = [("A", "Objectives and architecture", "context · problem · architecture · choices · limits and risks"),
             ("B", "Data and analysis scenarios", "sources · pipeline · rejection rates · 8 scenarios · 6 demos · governance"),
             ("+", "Annexes", "generated catalog · contribution matrix · AI usage declaration")]
    st = "".join(f'<div class="step"><span class="num">{a}</span><div><b>{b}</b><span>{c}</span></div></div>' for a, b, c in steps)
    S.append(head(None, "S U M M A R Y", "Two parts, one question:<br>can the plant's data be trusted?") + f'<div class="steps">{st}</div>')

    # ---------------- Part A
    qs = ["Monthly energy, per kWp per day", "Best and worst day of each month", "Heat effect at equal sunlight",
          "Dust (PM10) effect", "Rainy against dry days", "Inverter outages and weak days",
          "Data reliability per month", "Performance ratio over the year"]
    ql = "".join(f'<div class="q8"><em>Q{i+1}</em>{q}</div>' for i, q in enumerate(qs))
    S.append(head("Context", "A · 0 1 · C O N T E X T", "One small plant, three sources,<br>nobody sees them together.")
             + """<p class="quote">« How can the Faculty of Sciences of Sfax monitor and explain its solar plant's production
             from historical and live data, reliably, historised and auditable? »</p>"""
             + cards([("THE PLANT", "1 kWp, one Sungrow microinverter", "two PV inputs, on the roof of the Faculty of Sciences of Sfax"),
                      ("WHY A LAKEHOUSE", "Batches, corrections, a new column, erasure", "monthly files arrive late, are corrected, change format in July, and hold indoor readings that may have to be erased"),
                      ("WHO USES IT", "Plant manager and researchers", "monthly energy, outages, weather effects, data reliability")], cols=3)
             + f'<div class="qgrid">{ql}</div>')

    S.append(head("Architecture", "A · 0 2 · A R C H I T E C T U R E", "From raw files to answers,<br>rebuilt with one command.")
             + '<img class="arch" src="../docs/architecture.png">'
             + '<div class="side">' + cards([
                 ("SOURCES", "8 monthly CSV + live API", "landing zone data/raw/, iSolarCloud every 5 min → Redpanda"),
                 ("LAYERS", "Bronze → Silver → Gold", "Delta tables on SeaweedFS (S3), versioned"),
                 ("ENGINE", "DuckDB on Arrow", "SQL for rules, marts and the 8 questions; Superset reads a snapshot")], cols=1) + "</div>")

    S.append(head("Choices", "A · 0 3 · T E C H N I C A L   C H O I C E S", "Each tool earns its place.")
             + table(["CHOICE", "WHY", "ALTERNATIVE SET ASIDE"], [
                 ["<b>Delta Lake</b> (deltalake 1.6.6)", "ACID commits, versions and time travel, MERGE, CHECK constraints, schema evolution, all from Python through delta-rs", "Plain Parquet: no transactions, no history"],
                 ["<b>DuckDB 2.0.0</b>", "In-process SQL, reads Arrow without copying; window functions for deduplication and rules", "Spark: needs Java and several GB of memory"],
                 ["<b>SeaweedFS 4.48</b>", "S3 API in one container, runs on the laptop", "MinIO: community images no longer published"],
                 ["<b>PyArrow 26.0.1</b>", "Common in-memory format between delta-rs and DuckDB", "pandas: extra copies, weaker types"],
                 ["<b>Bronze by _batch_id</b>", "One partition per monthly file: reloading a batch is skipped, a single batch can be replaced", "By day: hundreds of tiny files"],
                 ["<b>Silver and Gold by month</b>", "Gold recomputes one month with overwrite + predicate; analyses filter by month", "No partition: every write rewrites everything"],
                 ["<b>Redpanda, Superset</b>", "Kafka API without a JVM for the stream; dashboards on a read-only DuckDB snapshot (no lock)", "Kafka, Grafana"]]))

    S.append(head("Choices", "A · 0 4 · L I M I T S   A N D   R I S K S", "What could break,<br>and what we did about it.")
             + table(["RISK", "IN SOLARSKIES", "MITIGATION"], [
                 ["<b>Volume</b>", "5,832 rows, 1.8 MB of CSV; a live feed every 5 min creates many small files", "OPTIMIZE + Z-order (demo 6): 32 files → 3"],
                 ["<b>Write concurrency</b>", "SeaweedFS has no commit lock for delta-rs: two writers on one table could overwrite a commit", "One writer per table (batch → pv_hourly, stream → pv_live); a lock is needed before sharing"],
                 ["<b>Security</b>", "Local only, no TLS, one S3 key; API credentials in .env", ".env is git-ignored, never printed; secrets scanned before every commit"],
                 ["<b>VACUUM cost</b>", "VACUUM with 0 h retention deletes the files of every older version: time travel before the erasure is lost", "Run only for erasure requests; each one logged in the erasure register"],
                 ["<b>Data</b>", "Live API returns no values for this microinverter; panel tilt unknown; 37 imputed values", "Flagged in Silver, stated in every affected answer"]]))

    # ---------------- Part B
    S.append(head("Data", "B · 0 1 · S O U R C E S", "Where the data comes from.")
             + table(["", "BATCH SOURCE", "LIVE SOURCE"], [
                 ["Publisher", "Faculty of Sciences of Sfax (plant operator): inverter export merged with the on-site weather station and air-quality sensor", "Sungrow iSolarCloud OpenAPI"],
                 ["URL", "not published online: export provided for the project (data/raw/, not in git)", "gateway.isolarcloud.com.hk (developer account, app key)"],
                 ["Licence", "<span class='todo'>[use permission / licence to confirm with the data owner]</span>", "Sungrow developer terms"],
                 ["Period", "01/01/2026 – 31/08/2026, hourly", "from 11/12/2026, every 5 min"],
                 ["Volume", "8 CSV files, 5,832 rows, 25 columns (26 from July), 1.8 MB", "119 rows, all values null (fault status 4)"]], cls="t small")
             + table(["COLUMNS USED", "UNIT", "NOTE"], [
                 ["Timestamp", "local time (UTC+1)", "key; no gaps, no duplicates"],
                 ["PV1/PV2 current, voltage, power; PV_Total_Power_W", "A, V, W", "empty 43 % of the time (night); PV total = PV1 + PV2"],
                 ["Solar_Radiation_Wm2, Outdoor_Temp_C, Humidity_pct, Pressure_hPa, wind", "W/m², °C, %, hPa, m/s", "horizontal sensor"],
                 ["Rain_mm", "mm", "running total per rain event → hourly rain derived"],
                 ["AQI_US, PM1/PM2.5/PM10", "µg/m³", "PM10 up to 986"],
                 ["Indoor temperature, humidity, pressure", "°C, %, Pa", "personal data risk: occupancy → GDPR demo"],
                 ["PV_imputed (from July)", "0/1", "schema change: 37 values filled by the data owner"]], cls="t small"))

    S.append(head("Pipeline", "B · 0 2 · B R O N Z E", "Bronze keeps every batch as it came.")
             + cards([("TABLE", "bronze/pv_hourly", "30 columns · 5,832 rows · 8 partitions by _batch_id · versions 0–7"),
                      ("TECHNICAL COLUMNS", "_source_file · _ingested_at · _batch_id · _schema_version", "added to every row at load"),
                      ("NORMALISATION", "Explicit types at read", "timestamp + float64 from a typed schema; names are normalised to snake_case in Silver"),
                      ("SCHEMA EVOLUTION", "PV_imputed arrives in July", "append with schema_mode='merge'; older rows read null")], cols=2)
             + out("""
write_deltalake(uri, data, mode="append", partition_by=["_batch_id"], schema_mode="merge", ...)
bronze  2026-06 skipped   rows=0    v5        <- reload of a known batch: idempotent
bronze  2026-07 loaded    rows=744  v6        <- new batch, new column""") + """<p class="note">NULL and not 0 for older
             rows: before July nobody recorded whether a value was filled in, so "unknown" is the honest answer; 0 would
             claim the values were all measured.</p>""")

    rules = [("pv_missing_daylight", "PV missing while radiation > 50 W/m²", 61), ("pv_power_inconsistent", "V × I differs from power by > 10 %", 36),
             ("rain_out_of_range", "hourly rain > 100 mm or < 0", 3), ("pv_without_sun", "PV > 5 W with zero radiation", 1),
             ("pv_out_of_range", "PV total outside 0 – 110 % of capacity", 0), ("pv_sum_mismatch", "PV1 + PV2 ≠ PV total (± 1 W)", 0),
             ("weather_out_of_range", "weather value outside physical range", 0)]
    S.append(head("Pipeline", "B · 0 3 · S I L V E R", "Silver: one clean row per hour,<br>bad rows kept aside, never lost.")
             + '<div class="two"><div>' + table(["RULE", "FAILS WHEN", "ROWS"], [[f"<code>{a}</code>", b, f"<b>{c}</b>"] for a, b, c in rules], cls="t small")
             + '<p class="note">101 rows (1.73 %) go to <code>silver/quarantine</code> with the names of the rules they failed.</p></div><div>'
             + cards([("KEY AND DEDUP", "site_id + ts_utc", "latest Bronze row per hour wins"),
                      ("DERIVED COLUMNS", "ts_utc, month, pv_fill, rain_mm_hour, aq_extreme", "indoor pressure Pa → hPa"),
                      ("REFERENCE DIMENSION", "silver/dim_site", "site, city, timezone, capacity 1,000 W, inverter; MERGE on site_id"),
                      ("INCREMENTAL", "only new Bronze batches", "MERGE inserts new keys; a replay adds 0 rows")], cols=1) + "</div></div>")

    S.append(head("Pipeline", "B · 0 4 · G O L D", "Three marts, recomputed<br>one month at a time.")
             + table(["MART", "GRAIN", "MAIN COLUMNS", "ROWS"], [
                 ["<code>gold/daily_yield</code>", "one row per day", "energy_kwh, specific_yield_kwh_kwp, peak_w, insolation_kwh_m2, rain_mm, pm10_avg, missing_daylight_hours, inverter_outage", "243"],
                 ["<code>gold/weather_vs_pv</code>", "month × radiation band × temperature band", "hours, avg_pv_w, avg_radiation_wm2, w_per_wm2, avg_pm25, avg_humidity_pct", "80"],
                 ["<code>gold/performance_ratio</code>", "one row per month", "energy_kwh, insolation_kwh_m2, pr_ghi, availability, imputed / filled / quarantined hours", "8"]])
             + out("""
write_deltalake(uri, part, mode="overwrite", predicate=f"month = '{month}'", ...)
gold    daily_yield         v12        <- only July rewritten when July arrives"""))

    rej = [("2026-01", 744, 8, "1.08"), ("2026-02", 672, 25, "3.72"), ("2026-03", 744, 1, "0.13"), ("2026-04", 720, 26, "3.61"),
           ("2026-05", 744, 1, "0.13"), ("2026-06", 720, 5, "0.69"), ("2026-07", 744, 17, "2.28"), ("2026-08", 744, 18, "2.42")]
    S.append(head("Pipeline", "B · 0 5 · R E J E C T I O N   R A T E S", "1.73 % rejected,<br>and we know why.")
             + '<div class="two"><div>' + table(["BATCH", "LOADED", "QUARANTINED", "REJECTED"],
                 [[a, b, c, f"<b>{d} %</b>" if float(d) > 3 else f"{d} %"] for a, b, c, d in rej] + [["<b>TOTAL</b>", "<b>5,832</b>", "<b>101</b>", "<b>1.73 %</b>"]], cls="t small")
             + "</div><div>" + cards([
                 ("FEBRUARY · APRIL", "3.7 % and 3.6 %", "inverter outages: sunny hours with no PV reading (rule pv_missing_daylight)"),
                 ("JULY · AUGUST", "2.3 % and 2.4 %", "V × I inconsistent on one input after the data owner's processing"),
                 ("HOW IT IS MEASURED", "governance/quality", "one row per batch × rule: rows checked, rows failed, %")], dark_last=True, cols=1) + "</div></div>")

    # scenarios: 2 per slide
    sc = [
        ("Q1", "How much energy each month, per kWp per day?", "q1_monthly_energy.sql",
         table(["month", "kWh", "kWh/kWp/day"], [["2026-01", "100.8", "3.25"], ["2026-03", "112.0", "3.61"], ["2026-05", "146.7", "4.73"], ["2026-06", "144.2", "4.81"], ["2026-08", "140.8", "4.54"], ["Jan–Aug", "<b>1,021</b>", ""]], cls="t mini"),
         "Production rises from 101 kWh in January to 147 kWh in May, then stays near 141–144 kWh. Per kWp, the plant gives 3.3 kWh a day in winter and 4.5–4.8 in summer. Insolation tripled between January and June, but energy rose only by 43 %: the tilted panels catch the low winter sun better than the flat sensor measures it (see Q8).",
         "hours in quarantine count as no production, so February and April are slightly underestimated."),
        ("Q2", "Best and worst day of each month?", "q2_best_worst_days.sql",
         table(["month", "best", "kWh", "worst", "kWh"], [["2026-01", "23/01", "4.80", "04/01", "0.77"], ["2026-02", "27/02", "5.27", "25/02", "0.00"], ["2026-04", "18/04", "5.53", "05/04", "0.00"], ["2026-07", "06/07", "5.36", "21/07", "3.19"]], cls="t mini"),
         "A clear day gives about 5–5.6 kWh in every month: the best day hardly depends on the season. Worst days in winter are overcast (0.77 kWh on 4 January), while in summer even the worst day gives over 3 kWh. The two zero days are not weather: they are the inverter outages of Q6.",
         "one day per extreme; a day with a partial outage can rank as worst for the wrong reason."),
        ("Q3", "At the same sunlight, how much output does heat cost?", "q3_heat_effect.sql",
         table(["W/m²", "°C", "hours", "W per W/m²"], [["600", "20–30", "273", "0.867"], ["600", "30–40", "350", "0.843"], ["800", "20–30", "29", "0.812"], ["800", "30–40", "33", "0.783"]], cls="t mini"),
         "At 600–800 W/m², moving from 20–30 °C to 30–40 °C lowers the output per unit of sunlight by about 3 %. This matches the known loss of silicon panels with heat. At 400 W/m² the trend reverses, because those hours are mornings and evenings where the sun angle dominates.",
         "air temperature, not panel temperature; April–August only; few hours above 800 W/m²."),
        ("Q4", "Do dusty days (high PM10) produce less?", "q4_dust_effect.sql",
         table(["PM10 level", "days", "PM10", "yield vs month"], [["cleanest third", "75", "13.8", "0.976"], ["middle third", "70", "26.0", "1.009"], ["dustiest third", "69", "65.5", "1.026"]], cls="t mini"),
         "No: the dustiest third of days yields 2.6 % more than the month's median, not less. Dusty days in Sfax are often dry, clear days, so sunlight wins over dust. Airborne dust and dust deposited on the panels are different things.",
         "PM10 is measured in the air; soiling on the panels and cleaning dates are not recorded."),
        ("Q5", "How do rainy days compare with dry days?", "q5_rain_effect.sql",
         table(["day type", "days", "kWh", "vs month"], [["dry", "200", "4.42", "0.962"], ["rainy (≥ 1 mm)", "34", "3.50", "0.811"]], cls="t mini"),
         "Rainy days produce 19 % less than their month's median. The cause is the cloud cover, not the rain itself: rainy days receive 3.4 kWh/m² of sunlight against 4.7 on dry days. A short shower does not stop production.",
         "the rain gauge reports a running total per event; its unit and reset are not confirmed."),
        ("Q6", "Which days lost production to an inverter outage?", "q6_underperformance.sql",
         table(["day", "kWh", "sunny hours missing"], [["24/02 · 25/02", "0.00", "9 · 9"], ["04/04 · 05/04", "0.00", "11 · 11"], ["5 partial days", "2.1 – 5.0", "3 – 4"]], cls="t mini"),
         "Nine days lost production, in two main episodes: 23–26 February and 4–6 April, with four full days at zero despite the sun. No other day ran below half its month's normal yield: when the inverter works, it works well. These outages explain the low availability of February and April (Q7).",
         "an outage is inferred from missing readings; a logger or network failure would look the same."),
        ("Q7", "How reliable is the data behind each month?", "q7_data_reliability.sql",
         table(["month", "measured %", "quarantined", "imputed"], [["2026-02", "<b>89.9</b>", "25", "0"], ["2026-04", "<b>92.5</b>", "26", "0"], ["2026-07", "99.7", "17", "22"], ["other months", "98.3 – 100", "1 – 18", "0 – 15"]], cls="t mini"),
         "Six months out of eight have at least 98 % of daylight hours measured. February and April fall to 90 % and 92.5 % because of the outages. July and August hold 37 values filled in by the data owner, flagged in Silver: their totals should be read with that caveat.",
         "counts daylight hours only; the imputation method is not documented."),
        ("Q8", "How does the performance ratio change over the year?", "q8_performance_ratio.sql",
         table(["month", "PR (horizontal)", "reading"], [["2026-01", "1.69", "tilt gain"], ["2026-03", "1.14", "tilt gain"], ["2026-06", "0.78", "normal"], ["2026-08", "0.86", "normal"]], cls="t mini"),
         "A real performance ratio cannot exceed 1, yet January reaches 1.69. The reason is the sensor: it measures radiation on a flat surface while the panels are tilted, and in winter a tilted panel receives far more than the flat sensor. From April on, values of 0.78–0.93 are plausible.",
         "a true PR needs plane-of-array radiation, so the tilt and azimuth of the panels."),
    ]
    for i in range(0, 8, 2):
        a, b = sc[i], sc[i + 1]
        S.append(head("Scenarios", f"B · 0 6 · S C E N A R I O S   {a[0]} – {b[0]}", f"{a[1]}<br>{b[1]}").replace("<h2>", '<h2 class="sm">')
                 + f'<div class="two">{scenario(*a, n_sql=9)}{scenario(*b, n_sql=9)}</div>')

    S.append(head("Demos", "B · 0 7 · D E M O S   1 – 2", "Schema evolution,<br>then a correction by MERGE.")
             + '<div class="two"><div>' + out("""
Demo 1: schema evolution
  v0 = batch 2026-06, PV_imputed in schema: False
  append 2026-07 without schema_mode:
      rejected (SchemaMismatchError)
  append 2026-07 with schema_mode='merge':
      PV_imputed in schema: True (v1)
  old June rows read PV_imputed = null: 720/720
  July imputed hours: 22""")
             + '<p class="note">A new column is refused unless asked for: a silent schema change cannot slip in. Older rows read <b>null</b>.</p></div><div>' + out("""
Demo 2: correction by MERGE + audit
  bronze: correction batch 2026-04-corr appended
          721 rows, v1
  silver: MERGE on site_id + ts_utc
          hour 2026-04-01 09:00: pv_total_w 477.5 -> 429.75
          1 row updated, rows 694 -> 694
  history: MERGE | reason='meter re-sent the hour'
           ticket=DEMO-2
  gold: April energy by time travel
        v0 = 130.975 kWh, now = 130.927 kWh""")
             + '<p class="note">The correction goes through Bronze then Silver; Gold\'s indicator is compared <b>before and after</b> with time travel.</p></div></div>')

    S.append(head("Demos", "B · 0 7 · D E M O S   3 – 4", "Erase a day everywhere,<br>refuse a bad row.")
             + '<div class="two"><div>' + out("""
Demo 3: GDPR erasure in every layer + VACUUM + register
  erase 2026-05-12          bronze  silver  gold
  rows before -> after        24->0   24->0   1->0
  still in version 0          24      24      1
  VACUUM: files removed       1       1       1
  version 0 readable after    False   False   False
  register: 1 request logged for the 3 tables
            in demo/erasure_register""")
             + '<p class="note">DELETE alone is not erasure: old versions still hold the rows until VACUUM. GDPR article 17.</p></div><div>' + out("""
Demo 4: CHECK constraint
  table configuration:
    delta.constraints.pv_total_non_negative
      = 'pv_total_w >= 0'
  append a row with pv_total_w = -5:
    DeltaError: 1 rows failed validation check.
  no new version: True; rows 743 (= 743)""")
             + '<p class="note">Atomicity: the whole write is refused, <b>no row</b> is written and no version is created.</p></div></div>')

    S.append(head("Demos", "B · 0 7 · D E M O S   5 – 6", "Read the past,<br>then compact the present.")
             + '<div class="two"><div>' + out("""
Demo 5: history + time travel
  history: v0 WRITE, v1 WRITE, v2 WRITE
  rows per version: {0: 744, 1: 1416, 2: 2160}
  as of the timestamp after the first batch: 744 rows
  RESTORE to v0 -> new version 3 (RESTORE), 744 rows""")
             + '<p class="note">The transaction log lists every version with its operation and metrics; RESTORE is itself a new version.</p></div><div>' + out("""
Demo 6: OPTIMIZE + Z-order
  30 micro-batch appends over 3 months -> 32 files
  OPTIMIZE by ['ts_utc', 'solar_radiation_wm2']:
    removed 32, added 3 -> 3 files
  same rows and totals before/after: True""")
             + '<p class="note">The stream creates small files; compaction with Z-order cuts them by ten without changing the data.</p></div></div>')

    S.append(head("Governance", "B · 0 8 · G O V E R N A N C E", "Every write leaves a trace.")
             + cards([("LINEAGE", "governance/lineage", "one row per write: source table@version → target table@version, batches, rows, run id"),
                      ("QUALITY LOG", "governance/quality", "batch × rule: rows checked, rows failed, % (56 rows = 7 rules × 8 batches)"),
                      ("CATALOG", "governance/catalog + docs/catalog.md", "generated by scanning the bucket: schema, version, rows, files, partitions, constraints"),
                      ("TESTS", "79 automated tests", "every task ends with its tests: idempotence, rules, MERGE, marts, demos, catalog, dashboard")], dark_last=True, cols=4)
             + out("""
step        source                  target                 rows   batches
bronze      CSV file                bronze/pv_hourly  v6    744   2026-07
silver      bronze/pv_hourly  v6    silver/pv_hourly  v1    727   2026-07
quarantine  bronze/pv_hourly  v6    silver/quarantine v1     17   2026-07
gold        silver/pv_hourly  v1    gold/daily_yield  v12    31   2026-07"""))

    S.append(head(None, "C O N C L U S I O N", "Eight months of a solar plant,<br>rebuilt with one command.")
             + cards([("WHAT WORKS", "Bronze → Silver → Gold, incremental", "8 batches, schema change, corrections, erasure, all versioned and audited"),
                      ("WHAT WE LEARNED", "Outages, not weather, cost the most", "9 outage days; rain −19 %; heat −3 %; dust no effect"),
                      ("NEXT STEPS", "Live values, true PR, alerts", "OAuth access to the API, panel geometry, outage alerts, commit lock and TLS")], dark_last=True, cols=3)
             + '<div class="stake">Sources: plant export (Faculty of Sciences of Sfax) · Sungrow iSolarCloud OpenAPI</div>')

    # ---------------- Annexes
    cat = catalog_rows()
    S.append(head(None, "A N N E X   1 · C A T A L O G", "The generated catalog.")
             + table(["TABLE", "VERSION", "ROWS", "FILES", "PARTITIONS", "COLUMNS", "LAST OPERATION"],
                     [[f"<code>{a}</code>", b, f"{c:,}", d, p, n, o] for a, b, c, d, p, n, o in cat], cls="t small")
             + '<p class="note">Read live from <code>governance/catalog</code>, written by <code>python -m solarskies.governance</code>; full schemas in <code>docs/catalog.md</code>.</p>')

    tasks = ["T0 Installation: SeaweedFS, Python, .env, Git", "T1 Data: source, batches, dictionary", "T2 Bronze ingestion",
             "T3 Live stream (API → Redpanda → Bronze)", "T4 Silver: rules, quarantine, MERGE, dimension", "T5 Gold marts",
             "T6 Six lakehouse demos", "T7 Governance: quality, lineage, catalog", "T8 SQL questions and Superset",
             "T9 Installation guide, slides, video"]
    owner = [0, 1, 0, 0, 1, 0, 1, 0, 1, 1]   # index in TEAM: five tasks each
    S.append(head(None, "A N N E X   2 · C O N T R I B U T I O N S", "Who did what.")
             + table(["TASK", TEAM[0].upper(), TEAM[1].upper()],
                     [[t, "<b>100 %</b>" if o == 0 else "–", "<b>100 %</b>" if o == 1 else "–"] for t, o in zip(tasks, owner)],
                     cls="t small")
             + '<p class="note">Tasks split equally: five per member, each task done entirely by the member it was assigned to.</p>')

    S.append(head(None, "A N N E X   3 · A I   U S A G E", "How we used AI, and how we checked it.")
             + cards([("TOOL", "Claude (Anthropic), through Claude Code", "an AI coding assistant working in the project folder"),
                      ("USED FOR", "Code, tests, documentation, video assembly", "drafting pipeline code and tests, data profiling, the installation guide, these slides and the video assembly"),
                      ("CHECKED BY", "Running everything", "every number in these slides comes from code we ran: 79 tests, the demo outputs and docs/questions.md"),
                      ("NOT DELEGATED", "Choices and interpretation", "problem statement, data source, architecture choices and the reading of results were decided and reviewed by the team")], cols=2))
    return S


CSS = """
@font-face{font-family:Manrope;src:url(../docs/assets/fonts/manrope-latin-wght-normal.woff2) format("woff2");font-weight:200 800}
@font-face{font-family:Caveat;src:url(../docs/assets/fonts/caveat-latin-600-normal.woff2) format("woff2");font-weight:600}
@page{size:1920px 1080px;margin:0}
*{box-sizing:border-box}body{margin:0;font-family:Manrope,sans-serif;color:#111}
section{position:relative;width:1920px;height:1080px;overflow:hidden;background:#f5f9fc;page-break-after:always;padding:0}
.mark{display:none}
.pills{position:absolute;right:60px;top:48px;display:flex;gap:8px}
.pill{font-size:16px;padding:5px 14px;border-radius:20px;color:#8a8682;border:1.5px solid transparent;font-weight:600}
.pill.on{border-color:#111;color:#111;font-weight:700}
.kick{position:absolute;left:60px;top:108px;margin:0;color:#1e8fd6;font-size:19px;font-weight:800;letter-spacing:5px;white-space:pre}
h2{position:absolute;left:60px;top:146px;margin:0;font-size:56px;line-height:1.1;font-weight:800;font-style:italic;color:#1e8fd6;letter-spacing:-1.5px}
h2.sm{font-size:36px;line-height:1.25}
.foot{position:absolute;left:60px;right:60px;bottom:26px;display:flex;justify-content:space-between;font-size:16px;color:#9a9692}
.grid{position:absolute;left:60px;right:60px;top:330px;display:grid;gap:22px}
.side .grid{left:1290px;right:60px;top:320px}
.fc{background:#fff;border:1.5px solid #d5e1ea;border-radius:12px;padding:22px 26px;display:flex;flex-direction:column;gap:6px}
.fc .k,.sc .k{margin:0 0 4px;color:#1e8fd6;font-size:15px;font-weight:800;letter-spacing:3px}
.fc b{font-size:28px}.fc span{font-size:22px;color:#62605f;line-height:1.4}
.fc.dark{background:#111;color:#fff;border-color:#111;box-shadow:8px 8px 0 #1e8fd6}.fc.dark span{color:#c9c5bf}
table.t{position:absolute;left:60px;right:60px;top:330px;width:1800px;border-collapse:collapse;background:#fff;font-size:24px}
.t th{background:#111;color:#fff;text-align:left;font-size:16px;letter-spacing:2.5px;padding:15px 20px}
.t td{padding:14px 20px;border-bottom:1.5px solid #e6eef4;vertical-align:top;line-height:1.35}
table.small{font-size:21px}.small td{padding:10px 18px}
.two table.t,.sc table.t{position:static;width:100%}
table.mini{font-size:19px}.mini td,.mini th{white-space:nowrap}.two pre.out{font-size:22px;padding:24px 28px}.mini th{font-size:13px;padding:8px 12px}.mini td{padding:6px 12px}
section:has(table.t+table.t) table.t:first-of-type{top:250px}
section:has(table.t+table.t) table.t+table.t{top:640px}
.two{position:absolute;left:60px;right:60px;top:320px;display:grid;grid-template-columns:1fr 1fr;gap:40px}
.two .grid{position:static}
.quote{position:absolute;left:60px;top:286px;margin:0;width:1800px;border-left:6px solid #1e8fd6;padding:4px 0 4px 24px;
  font-size:26px;font-style:italic;font-weight:600;line-height:1.4}
section:has(.quote) .grid{top:400px}
.qgrid{position:absolute;left:60px;top:700px;width:1800px;display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.q8{background:#fff;border:1.5px solid #d5e1ea;border-radius:12px;padding:20px 22px;font-size:24px;font-weight:600}
.q8 em{font-style:normal;color:#1e8fd6;font-weight:800;margin-right:10px}
.arch{position:absolute;left:60px;top:300px;width:1190px;max-height:700px;object-fit:contain;background:#fff;border:1.5px solid #d5e1ea;border-radius:12px;padding:12px}
pre{margin:0;font-family:"JetBrainsMono Nerd Font Mono","DejaVu Sans Mono",monospace}
pre.out{background:#111;color:#f2efe9;border-radius:12px;padding:20px 24px;font-size:21px;line-height:1.45;box-shadow:8px 8px 0 #1e8fd6;white-space:pre-wrap}
section > pre.out{position:absolute;left:60px;right:60px;top:720px}
.note{font-size:24px;line-height:1.45;color:#3b3937;margin:18px 0 0}
section > .note{position:absolute;left:60px;right:60px;bottom:70px}
.sc{background:#fff;border:1.5px solid #d5e1ea;border-radius:12px;padding:20px 24px;display:flex;flex-direction:column;gap:10px}
.sc .q{font-size:26px}.sc2{display:grid;grid-template-columns:auto 1fr;gap:22px}
pre.sql{background:#111;color:#f2efe9;border-radius:8px;padding:14px 16px;font-size:15px;line-height:1.4;white-space:pre;overflow:hidden}
.interp{margin:0 0 10px;font-size:19.5px;line-height:1.45}.lim{margin:0;font-size:18px;color:#156ea8;font-weight:600}
section:has(.sc) .two{top:255px;bottom:62px}.sc{gap:12px}
.steps{position:absolute;left:60px;top:360px;display:flex;flex-direction:column;gap:30px}
.step{display:flex;align-items:center;gap:30px}.step .num{width:96px;height:96px;border-radius:50%;border:5px solid #1e8fd6;
  background:#fff;display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:800;box-shadow:0 0 0 8px #e1f0fb}
.step b{display:block;font-size:34px}.step span{font-size:22px;color:#62605f}
.stake{position:absolute;left:60px;top:740px;background:#111;color:#fff;border-radius:40px;padding:18px 40px;font-size:26px;font-weight:800;box-shadow:6px 6px 0 #1e8fd6}
.todo{color:#d0021b;font-weight:700}
code{font-family:"JetBrainsMono Nerd Font Mono",monospace;font-size:.9em}
.blob{position:absolute;border-radius:50%;background:radial-gradient(circle at 35% 35%,#dcefff,#a8d4f5);opacity:.55}
.b1{width:520px;height:520px;right:-120px;top:-160px}.b3{width:380px;height:380px;right:40px;bottom:-170px;opacity:.45}
.tagrow{position:absolute;left:60px;top:46px;display:flex;gap:10px}
.tagp{border:1.5px solid #111;border-radius:20px;padding:4px 16px;font-size:18px;font-weight:700}
.tagp.solid{background:#1e8fd6;border-color:#1e8fd6;color:#fff}
.hero{position:absolute;left:60px;top:240px;margin:0;font-size:200px;line-height:1;font-weight:800;font-style:italic;color:#1e8fd6;letter-spacing:-6px}
.sub{position:absolute;left:66px;top:470px;margin:0;font-size:46px;font-weight:800}
.desc{position:absolute;left:66px;top:546px;margin:0;width:1100px;font-size:26px;line-height:1.45;color:#3b3937}
.team{position:absolute;left:66px;top:720px;display:flex;gap:70px}
.member{display:flex;flex-direction:column;align-items:center;gap:14px;font-size:26px}
.ring{width:150px;height:150px;border-radius:50%;border:6px solid #1e8fd6;background:#fff;display:flex;align-items:center;
  justify-content:center;font-size:54px;font-weight:800;box-shadow:0 0 0 8px #e1f0fb}
.by{position:absolute;left:70px;top:960px;margin:0;font-size:30px;font-family:Caveat,cursive;color:#62605f}
"""


def main() -> None:
    from playwright.sync_api import sync_playwright
    body = "".join(slide(s, i + 1) for i, s in enumerate(slides()))
    page = ROOT / "data" / "slides.html"
    page.parent.mkdir(exist_ok=True)
    page.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>")
    exe = (glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")) or [None])[0]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(page.as_uri())
        pg.wait_for_timeout(800)
        pg.pdf(path=str(OUT), width="1920px", height="1080px", print_background=True)
        b.close()
    print(f"-> {OUT}")


if __name__ == "__main__":
    from solarskies.cli import run as cli_run  # exits cleanly after reading Delta (see cli.py)
    cli_run(main)
