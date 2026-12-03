# Transcription accuracy

Scores word and character error rate against hand-corrected references.

## Run

```bash
uv pip install -e '.[eval]'
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3,local:medium
python -m evals.asr.run score
python -m evals.asr.run report
```

Hypotheses are cached per fixture and configuration, so scoring runs offline.

Flags for `run`, each recorded in the configuration label:

| Flag | Effect |
|---|---|
| `--glossary` | Use each fixture's glossary |
| `--dialogue-filter` | Filter in the source channel layout |
| `--no-audio-filter` | No denoise chain |
| `--adaptive-denoise` | Measured denoise chain |
| `--silence-aware` | Split in pauses |
| `--speech-isolation` | Transcribe separated vocals |
| `--isolation-model` | Separation model |
| `--isolation-filter` | Filter on the vocals |
| `--isolation-prefilter` | Filter before separation |

Also `--chunk-seconds`, `--prompt` and `--force`. The isolation flags other than
`--speech-isolation` take effect only with it.

### Judging speech isolation

```bash
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3 --no-audio-filter
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3 --speech-isolation
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3 --speech-isolation \
  --isolation-filter 'highpass=f=100,afftdn=nr=20:nf=-30,lowpass=f=7000,loudnorm=I=-16:TP=-1.5:LRA=11'
python -m evals.asr.run run --configs openrouter:openai/whisper-large-v3 --speech-isolation \
  --isolation-prefilter 'afftdn=nr=20:nf=-30'
```

## Fixtures

List clips and references in `fixtures/manifest.json`, starting from
`manifest.example.json`. Clips are gitignored; references are committed. A
fixture with missing media is skipped.

1. Choose 4–5 clips of 60–120 s: quiet dialogue, dialogue over music, a noisy
   scene, accented speech and many proper names.
2. Draft with `vida transcribe clip.mp4 -o clip.srt`.
3. Correct it by hand and save as `fixtures/<id>.reference.srt`. Timecodes are
   ignored.
4. Record a baseline before changing a setting.

## Reading results

Check **deletions** first: missing speech needs a different fix from wrong words.
Results are split by clip type.
