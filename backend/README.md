# Vida demo backend

A FastAPI service over the Vida SDK. Request handling and upload safety live
here; media and model work lives in `../vida`.

## Run

```bash
make up                                  # from the repo root, with the frontend
```

Natively:

```bash
make install                             # from the repo root
cd backend && ../.venv/bin/python run.py # http://localhost:8000, reloads on changes
```

`OPENROUTER_API_KEY` is read from the environment, `.env` or `.env.secret`.

## Endpoints

Under `/api/v1`, plus `GET /health`.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/upload` | Store a file and return its `video_path` |
| `DELETE` | `/upload` | Remove an upload |
| `POST` | `/transcribe` | Transcribe |
| `POST` | `/translate` | Transcribe and translate |
| `POST` | `/analyze` | Visual analysis |
| `POST` | `/process` | All stages |
| `POST` | `/process/stream` | All stages, as Server-Sent Events |
| `POST` | `/subtitles` | SRT or VTT text |
| `POST` | `/chat`, `/chat/stream` | Agent |
| `GET` | `/backends` | Usable backends and default models |

Requests may name `asr_model`, `translation_model`, `analysis_model` and
`synthesis_model` where the stage applies. Omitted ones use server defaults.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `VIDA_CORS_ORIGINS` | `http://localhost:3000` | Allowed browser origins |
| `VIDA_UPLOAD_DIR` | `/tmp/vida_uploads` | Upload storage |
| `VIDA_MAX_UPLOAD_MB` | `1024` | Upload limit |

SDK variables apply too.

## Design

- One `Vida` client serves the process, so connections are pooled.
- One uvicorn worker, because the client and agent are process-wide singletons.
- Every client-supplied `video_path` goes through `resolve_upload()`, which
  confines it to the upload directory.
- Stream errors are sent as `error` events.

## Docker

The image builds from the repo root (`compose.yaml` sets this), installs system
ffmpeg, and keeps uploads on a volume at `/data/uploads`. Speech isolation is not
installed in it.
