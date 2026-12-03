# Visual analysis comparison

Measures whether still frames can replace video input for visual analysis.

| Arm | Sent per window | Needs |
|---|---|---|
| `video` | a clip with audio | a video-capable model |
| `frames_text` | stills and transcript text | an image model; waits for transcription |
| `frames_audio` | stills and an audio slice | an image and audio model |

A failed window is recorded as failed; arms never fall back to each other.

## Run

```bash
.venv/bin/python -m evals.run run --videos vids/ --out evals/results
cp evals/questions.example.json evals/questions.json   # fill in real answers
.venv/bin/python -m evals.run score --out evals/results --questions evals/questions.json
.venv/bin/python -m evals.run report --out evals/results
```

Flags for `run`: `--arms`, `--frames 6,12,30`, `--window`, `--overlap`,
`--concurrency`, `--audio-format`, `--model`, `--synthesis-model`, `--force`,
`--keep-scratch`.

## Scoring

Each arm describes a video once. A judge model answers your questions from that
description only, scoring 0 (absent), 1 (vague) or 2 (clear).

Questions are either **descriptive** (setting, objects, on-screen text) or
**temporal** (order, direction, change), and are reported separately.

Compare quality on both kinds, whether more frames closes any temporal gap, and
the requests, bytes and time each arm uses. Use a dozen or more varied videos
before drawing conclusions.
