# Implementation

## Packaging

`vida` is a PEP 420 namespace: no wheel ships `vida/__init__.py`, so separately
installed packages share it. Each folder under `vida/` is one package.
`leaves_path.yaml` lists them.

All packages use one setup script, `leaf_setup.py`, linked as `_pkg/setup.py`.
It maps `vida.<folder>` to the folder above `_pkg/`. The root `pyproject.toml`
defines `vida-sdk`, which holds no code, and makes the repository a uv workspace.

## Dependencies between packages

```
common ◄─ media ◄─ asr, analyze
common ◄─ translate, separation
client ◄─ common, media, asr, translate, analyze, separation
agent  ◄─ client
```

Stage packages (`asr`, `translate`, `analyze`, `separation`) do not import each
other. `vida.client` composes them. Nothing but `agent` imports LangGraph.
Anything crossing a package boundary is a model from `vida.common.types`.

## Transcription

1. Probe the file.
2. Extract the first audio track to 16 kHz mono FLAC, applying the filters.
3. Detect the language from the original media.
4. Split long audio into overlapping chunks and transcribe them concurrently.
5. Shift timestamps onto the global timeline and remove duplicates at seams.

Backends only see one chunk, with a timeline starting at zero. Splitting and
merging belong to `vida/asr/pipeline.py`.

Filter order matters: `dialogue_filter` runs before the mono downmix because it
reads the source channels; `audio_filter` runs after because it is calibrated on
16 kHz mono.

### Noise

The fixed chain assumes a noise floor of -30 dB. Adaptive denoise measures it
from per-window RMS levels. On one recording with noise mixed in:

| | noise floor | speech | margin |
|---|---|---|---|
| clean | -53.9 dB | -29.0 dB | 24.9 dB |
| light noise | -48.8 dB | -28.9 dB | 19.9 dB |
| moderate noise | -38.3 dB | -28.5 dB | 9.8 dB |
| heavy noise | -28.7 dB | -25.7 dB | 2.9 dB |

Spectral denoising is skipped at a margin of 20 dB or more and strengthened
below 10 dB. An unmeasurable source keeps the configured chain. These bands rest
on synthetic noise over one speaker.

The silence filter (`vida/asr/silence.py`) is calibrated on filtered audio, so
changes to filtering affect which segments it drops.

### Speech isolation

Separation models are trained on untreated mixes, so this path extracts stereo
44.1 kHz audio, separates the vocals, and only then filters and downmixes.
`audio_filter` and adaptive denoise do not apply to it. One model instance is
loaded per client and calls are serialized.

## Translation

Segments are sent as `<s id="N">…</s>` and matched back by id, which keeps a
translated transcript a valid subtitle track. A new default model must preserve
the markers.

## Analysis

The video is analyzed clip by clip, then summarized. `process()` does not wait
for the transcript, so the two stages run concurrently.

## Models and configuration

A model id resolves from the per-call argument, then the config field, then the
backend default. Per-call values never modify shared config, so one client can
serve many requests. Config is dataclasses with environment defaults.

## Rule for accuracy settings

A new audio or decoding setting ships off, and becomes a default only after
`evals/asr` shows a lower word error rate on real recordings.
