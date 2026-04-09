# DialNexa / Crio Call Analytics V1

Local-first backend for ingesting sales / booking calls, transcribing them, computing audio and conversation metrics, extracting deterministic signals, scoring risk, generating reports, and optionally sending each processed call to Groq for deeper qualitative analysis.

This repo is designed for one developer running everything on a laptop.

## What This Project Does

For each call, the system can:
- ingest metadata and audio file references from CSV
- resolve local files and safely reject unsupported Google Drive links
- transcribe the call with Deepgram
- save transcript + diarized utterances
- compute audio metrics with `librosa`
- extract rules-based booking / friction / objection signals
- infer coarse call stages
- compute transparent call scores
- write per-call JSON artifacts
- create Groq prompt packages
- optionally ask Groq to analyze the call and write a per-call Markdown assessment

For each campaign, the system can:
- batch import calls
- batch process all ready calls
- generate internal and client-facing reports
- export a wide call-wise CSV that includes deterministic metrics and Groq-derived fields
- generate an aggregate campaign Markdown summary from all Groq call analyses

## Tech Stack

- Python 3.11+ target
- FastAPI
- SQLite
- SQLAlchemy ORM
- Deepgram
- librosa
- pandas
- Jinja2
- pytest
- optional Groq call-by-call analysis using `openai/gpt-oss-120b`

Notes:
- The code was also made compatible with the current local runtime used in this workspace.
- No Docker, Redis, Celery, or Postgres are used.

## Repo Layout

```text
app/
  api/
    routes/
  core/
  db/
  models/
  schemas/
  services/
    ingestion/
    transcription/
    audio_analysis/
    signal_extraction/
    stage_analysis/
    scoring/
    reporting/
    llm_analysis/
  utils/
scripts/
tests/
sample_data/
data/
reports/
```

Key files:
- API entrypoint: [app/main.py](/Users/shreeyashkanwade/Desktop/project%20x/app/main.py)
- Processing pipeline: [app/services/pipeline.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/pipeline.py)
- Deepgram client: [app/services/transcription/deepgram_client.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/transcription/deepgram_client.py)
- Audio metrics: [app/services/audio_analysis/service.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/audio_analysis/service.py)
- Signal extraction: [app/services/signal_extraction/service.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/signal_extraction/service.py)
- Scoring: [app/services/scoring/service.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/scoring/service.py)
- Campaign report generation: [app/services/reporting/service.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/reporting/service.py)
- Groq per-call analysis: [app/services/llm_analysis/service.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/llm_analysis/service.py)
- Groq aggregation export: [app/services/llm_analysis/aggregation.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/llm_analysis/aggregation.py)

## Data Model

Main tables:
- `campaigns`
- `calls`
- `transcripts`
- `utterances`
- `call_metrics`
- `call_signals`
- `call_stage_analysis`
- `report_artifacts`

SQLite database path by default:
- `data/call_analytics.db`

## End-To-End Flow

### 1. Campaign Creation
Create a campaign via API or create rows in the database through the API helper endpoints.

### 2. Call Import
The importer reads a CSV, creates `Call` rows, and resolves `audio_path`.

Implemented resolution behavior:
- local file path: supported
- relative path with `audio_base_dir`: supported
- Google Drive link: detected, stored as a structured failure, batch continues

### 3. Processing
Each ready call moves through:
1. transcription
2. utterance persistence
3. audio analysis
4. deterministic signal extraction
5. stage inference
6. transparent scoring
7. JSON artifact writing
8. optional Groq prompt generation and optional Groq LLM analysis

### 4. Campaign Reporting
After processing, campaign reports and summaries are generated.

## Processing Statuses

Each call has one of:
- `pending`
- `ready`
- `processing`
- `completed`
- `failed`
- `resolution_failed`

## Setup

From the repo root:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env`.

Minimum required for live transcription:

```env
DEEPGRAM_API_KEY=your_deepgram_api_key
TRANSCRIPTION_PROVIDER=deepgram
```

Optional for Groq analysis:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
ENABLE_GROQ_CALL_ANALYSIS=true
```

Start the API:

```bash
uvicorn app.main:app --reload
```

If `uvicorn` is not found:

```bash
source venv/bin/activate
uvicorn app.main:app --reload
```

or:

```bash
venv/bin/uvicorn app.main:app --reload
```

## Environment Variables

Important settings:

```env
APP_NAME=DialNexa Call Analytics V1
DATABASE_URL=sqlite:///./data/call_analytics.db
DEEPGRAM_API_KEY=your_deepgram_api_key_here
DEEPGRAM_MODEL=nova-2
TRANSCRIPTION_PROVIDER=deepgram
FIXTURE_TRANSCRIPT_DIR=sample_data/fixtures
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
GROQ_BASE_URL=https://api.groq.com/openai/v1/chat/completions
ENABLE_GROQ_CALL_ANALYSIS=false
REPORTS_DIR=reports
DEFAULT_AUDIO_BASE_DIR=sample_data/audio
LOG_LEVEL=INFO
```

## API Endpoints

Available routes:
- `GET /health`
- `POST /campaigns`
- `GET /campaigns`
- `GET /campaigns/{campaign_id}`
- `POST /campaigns/{campaign_id}/import`
- `POST /campaigns/{campaign_id}/process`
- `GET /calls/{call_id}`
- `GET /calls/{call_id}/status`
- `GET /calls/{call_id}/transcript`
- `GET /calls/{call_id}/metrics`
- `GET /calls/{call_id}/signals`
- `POST /campaigns/{campaign_id}/reports`
- `GET /campaigns/{campaign_id}/reports`

Swagger docs:
- `http://127.0.0.1:8000/docs`

## CSV Import Format

Required columns:
- `external_call_id`
- `audio_path`

Optional columns:
- `agent_id`
- `customer_id`
- `call_timestamp`
- `duration_sec`
- `booking_outcome`
- `attendance_outcome`
- `crm_status`
- `source_url`

Example:

```csv
external_call_id,audio_path,agent_id,customer_id,call_timestamp,duration_sec,booking_outcome,attendance_outcome,crm_status,source_url
call_001,/absolute/path/to/call_001.mp3,agent_1,customer_1,2026-04-07T10:00:00,240,booked,attended,confirmed,
```

## Local Workflow For Real Calls

Example flow:

1. Create a campaign:

```bash
curl -X POST http://127.0.0.1:8000/campaigns \
  -H "Content-Type: application/json" \
  -d '{"name":"Voice AI Assignment","client_name":"Crio"}'
```

2. Import a CSV:

```bash
curl -X POST http://127.0.0.1:8000/campaigns/2/import \
  -H "Content-Type: application/json" \
  -d '{"csv_path":"/absolute/path/to/call_batch_import.csv"}'
```

3. Process the campaign:

```bash
curl -X POST http://127.0.0.1:8000/campaigns/2/process \
  -H "Content-Type: application/json" \
  -d '{"regenerate_reports":true}'
```

## CLI Scripts

Ingestion:

```bash
python scripts/ingest_calls.py --campaign-id 1 --csv-path sample_data/metadata/sample_calls.csv --audio-base-dir sample_data/audio
```

Process one call:

```bash
python scripts/process_call.py --call-id 1
```

Process one campaign:

```bash
python scripts/process_campaign.py --campaign-id 1
```

Regenerate reports:

```bash
python scripts/regenerate_report.py --campaign-id 1
```

Backfill audio metrics:

```bash
python scripts/backfill_metrics.py
```

Generate Groq prompt files or call Groq:

```bash
python scripts/run_groq_call_analysis.py --campaign-id 2
python scripts/run_groq_call_analysis.py --campaign-id 2 --run-llm
```

Export campaign CSV + aggregate Groq summary:

```bash
python scripts/export_campaign_groq_summary.py --campaign-id 2
```

## What Gets Saved

### Database

Main DB file:
- [data/call_analytics.db](/Users/shreeyashkanwade/Desktop/project%20x/data/call_analytics.db)

### Per-Call Artifacts

For each processed call:
- `call_<id>_transcript.json`
- `call_<id>_utterances.json`
- `call_<id>_metrics.json`
- `call_<id>_signals.json`
- `call_<id>_groq_prompt.md`
- `call_<id>_groq_analysis.md`
- `call_<id>_groq_analysis.json`

Example folder:
- [reports/campaign_2/calls](/Users/shreeyashkanwade/Desktop/project%20x/reports/campaign_2/calls)

### Campaign Artifacts

Generated per campaign:
- internal Markdown report
- client-facing Markdown report
- internal HTML report
- client-facing HTML report
- campaign summary JSON
- campaign-wide call-wise CSV
- campaign-wide Groq aggregate summary Markdown

Example folder:
- [reports/campaign_2](/Users/shreeyashkanwade/Desktop/project%20x/reports/campaign_2)

## Groq Analysis Layer

The Groq layer works in two steps:

### 1. Prompt Packaging
For every completed call, the system can build a Groq-ready Markdown package containing:
- call metadata
- transcript
- utterance timeline
- audio metrics
- deterministic signals
- stage analysis
- explicit analysis instructions

### 2. Groq Completion
If `GROQ_API_KEY` is configured and `--run-llm` is used, the system calls Groq with:
- model: `openai/gpt-oss-120b`

Outputs:
- analysis Markdown
- raw JSON response

### 3. Campaign Aggregation
The exporter reads:
- database metrics/signals
- Groq `.md`
- Groq `.json`

It then creates:
- a wide CSV with call-wise deterministic and Groq-derived fields
- an aggregate Markdown summary of the campaign

## What The Call-Wise CSV Includes

The campaign export CSV is intentionally wide.

It includes:
- call metadata
- transcript stats
- utterance count
- all `CallMetrics` columns
- all `CallSignals` columns
- stage summaries
- internal/client summaries
- Groq prompt path
- Groq analysis path
- Groq risk label
- Groq outcome risk
- Groq confidence
- Groq issue tags
- Groq token usage
- Groq narrative sections extracted from each call analysis

## Sample Data

Included sample assets:
- sample CSV: [sample_data/metadata/sample_calls.csv](/Users/shreeyashkanwade/Desktop/project%20x/sample_data/metadata/sample_calls.csv)
- sample audio: [sample_data/audio](/Users/shreeyashkanwade/Desktop/project%20x/sample_data/audio)
- fixture Deepgram responses: [sample_data/fixtures](/Users/shreeyashkanwade/Desktop/project%20x/sample_data/fixtures)

These are useful for offline tests and local demos.

## Google Drive Support

Current behavior:
- Drive URLs are detected
- unsupported links are marked as `resolution_failed`
- the rest of the batch continues

Not implemented yet:
- authenticated Google Drive download
- Drive folder enumeration
- OAuth / service-account flows

Boundary for future work:
- [app/services/ingestion/resolvers.py](/Users/shreeyashkanwade/Desktop/project%20x/app/services/ingestion/resolvers.py)

## Tests

Run all tests:

```bash
PYTHONPATH=. venv/bin/pytest
```

Coverage currently includes:
- CSV ingestion
- resolver behavior
- signal extraction
- scoring
- report generation
- processing pipeline
- Groq prompt generation
- Groq aggregation export
- API health endpoint

## Known Limitations

- Processing is synchronous and single-process.
- Campaign processing skips calls already marked `failed` or `completed`; reruns should use a new campaign or reset statuses.
- Deterministic heuristics are intentionally simple and may over-tag some objections.
- Groq aggregate labels can vary in wording because the model is generative.
- XLSX export is not implemented yet; the campaign export is CSV.
- FastAPI startup currently uses `on_event("startup")`, which emits a deprecation warning.

## Troubleshooting

### `uvicorn: command not found`

Use the virtualenv:

```bash
source venv/bin/activate
uvicorn app.main:app --reload
```

### `DEEPGRAM_API_KEY is not configured`

Add the key to `.env`, restart the server, and reprocess with a new campaign or reset the failed calls.

### Drive links import but do not process

That is expected in V1. Drive resolution is stubbed only.

### Groq prompts exist but no Groq analyses were written

Check:
- `GROQ_API_KEY`
- `ENABLE_GROQ_CALL_ANALYSIS=true`
- whether you used `--run-llm`
- whether outbound network access to `api.groq.com` was allowed

### CSV export exists but IDE/Finder does not show it

Use terminal:

```bash
ls -l reports/campaign_2
find reports/campaign_2 -maxdepth 1 -name "*.csv"
```

## Recommended Next Improvements

- add XLSX export with `openpyxl`
- normalize Groq output labels before aggregation
- add explicit retry/reset tooling for failed calls
- improve deterministic objection/friction heuristics
- add campaign-level API endpoints for Groq export artifacts
- replace startup event hook with FastAPI lifespan
