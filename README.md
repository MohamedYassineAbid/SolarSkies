# SolarSkies: a data lakehouse for a solar plant in Sfax

I3 Data Engineering · Projet Data Lakehouse · Faculty of Sciences of Sfax · 15/12/2026
**Team:** Mohamed Yassine Abid · Ahmed Bensalah

> How can the Faculty of Sciences of Sfax monitor and explain its solar plant's production from historical
> and live data, reliably, historised and auditable?

Hourly PV, weather and air-quality data from a 1 kWp plant (January–August 2026), plus the live Sungrow
iSolarCloud feed, stored as **Delta Lake** tables on **SeaweedFS**, refined **Bronze → Silver → Gold**, queried
with **DuckDB** and shown in **Superset**. 100 % open source, no Java, no Spark.

![Architecture](docs/architecture.png)

## Deliverables

| # | Deliverable | File |
|---|---|---|
| 1 | Installation guide (PDF, 7 pages, Linux / macOS and Windows commands) | [deliverables/1-installation-guide.pdf](deliverables/1-installation-guide.pdf) |
| 2 | Presentation, sketch style (20 slides + 3 annexes: catalog, contributions, AI usage) | [deliverables/2-presentation.pdf](deliverables/2-presentation.pdf) · [speaker notes](deliverables/2-presentation-notes.md) |
| 3 | Demonstration video (5:00, 7 timed shots, recorded live, narrated) | [deliverables/3-demo-video.mp4](deliverables/3-demo-video.mp4) · [captions](deliverables/3-demo-video-captions.srt) |

Supporting documents: [data dictionary](docs/data-dictionary.md) · [business questions and answers](docs/questions.md)
· [generated catalog](docs/catalog.md) · [installation guide source](docs/install-guide.md).

## Repository

| Path | Content |
|---|---|
| `src/solarskies/` | the pipeline: `bronze.py`, `silver.py`, `gold.py`, `governance.py`, `analysis.py`, `pipeline.py`, `dashboard.py`, `stream/`, `demos/` (the six demos) |
| `sql/questions/` | the 8 business questions in SQL |
| `tests/` | 79 tests, one suite per task |
| `docker-compose.yml`, `docker/` | SeaweedFS 4.48, Redpanda, Superset |
| `scripts/show.py` | read-only views used in the video: Bronze state, Gold month, quality, lineage, history, versions compared, catalog, rejection rates |
| `scripts/sketchdeck/`, `scripts/video/`, `scripts/md2html.py` | rebuild the presentation, the video (with its narration) and the installation guide |
| `scripts/stream.sh`, `scripts/sungrow_probe.py`, `scripts/sungrow_oauth.py` | run the live stream; check API access |
| `deliverables/` | the three deliverables |

The source CSV files (`data/raw/`) are not in the repository: the plant data is not public. Section 4.4 of
the installation guide says where to put them.

## Quick start

```bash
cp .env.example .env              # Windows: Copy-Item .env.example .env   (then fill in the values)
uv sync                           # Python 3.13 with deltalake 1.6.6, duckdb 2.0.0, pyarrow 26.0.1
docker compose up -d              # SeaweedFS (S3 on 127.0.0.1:8333)

uv run python -m solarskies.pipeline --reset   # Bronze -> Silver -> Gold -> governance
uv run python -m solarskies.demos              # the six Delta Lake demos
uv run python -m solarskies.analysis           # 8 questions -> docs/questions.md + DuckDB snapshot
uv run pytest                                  # 79 tests
```

The installation guide gives every step for Linux / macOS and Windows, plus the dashboard and the live stream.

## Rebuild the deliverables

```bash
uv run --no-project --with playwright python -I scripts/sketchdeck/build.py   # -> deliverables/2-presentation.pdf + notes
uv run --no-project --with playwright python -I scripts/video/render.py       # -> data/video/solarskies-demo.mp4
uv run python scripts/video/narrate.py                                         # + voice-over -> data/video/solarskies-demo-voice.mp4
```

The video is assembled from real recordings: `scripts/video/record.sh <shot>` records a terminal shot with
asciinema, and `scripts/video/superset.py` records the dashboard. The narration uses Fish Audio text-to-speech
(`FISH_API_KEY` and `FISH_VOICE_ID` in `.env`).

## Security

Secrets live only in `.env`, which git ignores: S3 keys, Sungrow API credentials, Superset secret and admin
password, Fish Audio key. No code prints them. `.env.example` lists the variables with empty values.
