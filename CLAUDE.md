# CLAUDE.md

Guidance for Claude Code in this repository.

## Layout

- `vida/<name>/` — one pip package each (`vida-<name>`), with packaging in `_pkg/`. `vida` is a namespace: never add `vida/__init__.py`. See `docs/implementation.md`.
- `leaves_path.yaml`, `leaf_setup.py`, root `pyproject.toml` (`vida-sdk`, uv workspace).
- `testing/` — shared test helpers and layout checks.
- `backend/`, `frontend/` — demo FastAPI service and Next.js UI.
- `evals/` — visual analysis comparison; `evals/asr/` — word error rate.

## Commands

```bash
make install
make test
make lint
make wheels
make up | make dev | make down
VIDA_LIVE_SMOKE=1 uv run pytest vida/client/test/test_live_smoke.py   # real API
uv pip install -e '.[eval]' && python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3
```

`asyncio_mode = "auto"`, so async tests need no marker. Release is tag-driven (`docs/publishing.md`).

## Invariants

- Public entry point: `vida.client.Vida`. Stage packages stay independent of each other; shared models live in `vida.common.types`. Only `vida.agent` imports LangGraph.
- Backends see one chunk with timestamps from zero. Global timeline logic belongs in `vida/asr/pipeline.py`.
- Segment ids survive translation through the `<s id="N">` markers.
- `Vida.process()` passes `transcript=None` to analysis so the stages run concurrently. Keep it that way.
- Per-call model overrides use `dataclasses.replace`; never mutate shared config. One model covers the language probe and all chunks of a file.
- Language detection reads the original media (`probe_source`), not processed audio.
- `dialogue_filter` runs before the mono downmix, `audio_filter` after. Changing filtering affects the thresholds in `vida/asr/silence.py`.
- Speech isolation extracts unfiltered stereo 44.1 kHz, separates, then filters. `audio_filter` and adaptive denoise do not apply. `audio_separator` is imported lazily.
- `measure_noise` returning `None` means keep the configured chain. `ametadata` prints `-inf` for digital silence; `_parse_windows` excludes it.
- The vocabulary prompt is built once in `transcribe_audio_file()`. On OpenRouter it is a provider option and may be silently ignored.
- Hosted response fields are provider-dependent; `whisper_response.py` tolerates absence, and silence filtering keeps segments with no probability.
- All ffmpeg work goes through `vida.media`.
- Accuracy settings ship off until `evals/asr` shows an improvement.

## Demo backend

One process-wide `Vida` (`backend/api/deps.py`), one uvicorn worker. Client-supplied paths go through `resolve_upload()`. SSE endpoints report errors as events. The image builds from the repo root. `NEXT_PUBLIC_API_URL` is fixed at frontend build time.

## Frontend

Read `frontend/AGENTS.md` before writing Next.js code.

## Conventions

- Ruff, line length 100.
- Comments explain why, citing a measurement for non-obvious thresholds.
- Every async public method has a `*_sync` twin.
- A new setting needs a config field, an environment variable, and entries in `README.md` and `.env.example`.
