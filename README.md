# Vida

A Python SDK for getting text out of video: **transcribe** what is said,
**translate** it into any language with timestamps intact, and **analyze** what
the video shows.

```python
import asyncio
from vida.client import Vida

async def main():
    async with Vida() as vida:
        transcript = await vida.transcribe("talk.mp4")
        spanish = await vida.translate(transcript, "Spanish")
        spanish.save("talk.es.srt")

asyncio.run(main())
```

## Why it is quick

- Only audio goes to the speech model: 16 kHz mono FLAC, not video.
- Long audio is split into overlapping chunks that are transcribed in parallel.
- Translation is batched and concurrent, across segments and languages.
- `process()` runs transcription and visual analysis at the same time.

## Install

```bash
pip install vida-sdk                      # transcription, translation, analysis, CLI
pip install 'vida-sdk[openai]'            # OpenAI Whisper backend
pip install 'vida-sdk[local]'             # faster-whisper, offline
pip install 'vida-sdk[local,cuda]'        # CUDA 12 runtime for the local GPU path
pip install 'vida-sdk[agent]'             # chat agent
pip install 'vida-sdk[all]'               # openai, local and agent
pip install 'vida-sdk[separation-cpu]'    # speech isolation on the CPU
pip install 'vida-sdk[separation-gpu]'    # speech isolation on an NVIDIA GPU
```

`vida-sdk` installs a set of smaller packages, one per module under `vida`; each
can also be installed alone. See [docs/install.md](docs/install.md).

ffmpeg is required. A system install is used when present, otherwise the binary
from `imageio-ffmpeg`. Speech isolation needs a system `ffmpeg` and `ffprobe`.

## Configure

```bash
export OPENROUTER_API_KEY=...
```

One key covers transcription, translation and analysis. `OPENAI_API_KEY` is only
for the `openai` backend, and `local` needs no key. A `.env` or `.env.secret`
file found upward from the working directory is loaded automatically.

## Usage

```python
transcript = await vida.transcribe("talk.mp4", language="en")
transcript.text
transcript.segments[0].start
transcript.save("talk.srt")                       # .srt, .vtt, .txt or .json

japanese = await vida.translate(transcript, "Japanese")
several = await vida.translate_all(transcript, ["Spanish", "French"])

analysis = await vida.analyze("talk.mp4", query="What product is shown?")

insight = await vida.process("talk.mp4", translate_to=["Spanish"], analyze=True)
paths = await vida.subtitles("talk.mp4", languages=["Spanish"], fmt="srt")
```

Every method has a blocking twin, such as `transcribe_sync`. They raise inside a
running event loop.

### Command line

```bash
vida transcribe talk.mp4 -o talk.srt
vida translate  talk.mp4 --to Spanish --to Japanese
vida analyze    talk.mp4 -q "what is being demonstrated?"
vida info       talk.mp4
vida backends
```

### Backends and models

| Backend      | Notes |
|--------------|-------|
| `openrouter` | Default. `openai/whisper-large-v3`. |
| `openai`     | `whisper-1` from OpenAI. 25 MB per request, handled by chunking. |
| `local`      | `faster-whisper`, offline. Downloads weights on first run. |

`auto` takes the first configured backend, preferring `openrouter`.

```python
vida = Vida(asr_backend="local", asr_model="medium")
await vida.transcribe("a.mp4", model="openai/whisper-large-v3-turbo")
await vida.translate(transcript, "Japanese", model="qwen/qwen3-max")
```

Model ids are passed to the provider untouched. `process()` and `subtitles()`
accept `asr_model` and `translation_model`; `process()` also accepts
`analysis_model` and `synthesis_model`. Models without segment timestamps return
a single cue covering the audio.

## Transcription accuracy

**Noise cleanup** is on by default: an ffmpeg chain band-limits, denoises and
levels the audio. Whisper tends to go silent through noise, so this recovers
speech. On one wind-heavy clip:

| | segments | speech covered | words |
|---|---|---|---|
| no filter | 26 | 70s | 122 |
| default chain | 32–38 | 92–113s | 152–168 |

Set `VIDA_ASR_AUDIO_FILTER=""` for clean studio audio.

**Language** is detected from the opening 30 seconds and pinned for the whole
file. Detection can be wrong on noisy audio, so pass `language=` when you know
it. Set `VIDA_ASR_DETECT_SECONDS=0` for multilingual recordings.

**Vocabulary:** name what the model cannot guess.

```python
await vida.transcribe("film.mp4", language="en", glossary=["Aelith", "Corvain"])
```

On `openrouter` the glossary travels as a provider option, and a provider that
does not accept a prompt ignores it.

### Optional settings

All are off by default. Measure them on your own material with
[`evals/asr`](evals/asr/README.md).

| Setting | Effect |
|---|---|
| `VIDA_ASR_SPEECH_ISOLATION=true` | Transcribe only the separated vocal stem |
| `VIDA_ASR_ADAPTIVE_DENOISE=true` | Shape the denoise chain to the measured noise floor |
| `VIDA_ASR_DIALOGUE_FILTER='pan=mono\|c0=FC'` | Keep only the centre channel of 5.1 audio |
| `VIDA_ASR_SILENCE_AWARE_CHUNKING=true` | Place chunk boundaries in pauses |

### Speech isolation

For speech under music or effects, a source-separation model
([audio-separator](https://pypi.org/project/audio-separator/)) can extract the
vocals before transcription.

```bash
pip install 'vida-sdk[separation-cpu]'    # or separation-gpu, never both
vida transcribe film.mp4 --isolate-speech
```

```python
from vida.common import ASRConfig, VidaConfig
vida = Vida(VidaConfig(asr=ASRConfig(speech_isolation=True)))
```

The audio is extracted as unfiltered stereo 44.1 kHz, separated, then filtered
and downmixed. Language detection uses the original audio.

- Model weights download on first use.
- Both extras install PyTorch. On Linux the default wheel includes CUDA; for a
  CPU-only install, first run
  `pip install torch --index-url https://download.pytorch.org/whl/cpu`.
- The extra selects the ONNX Runtime build. The default model runs on PyTorch,
  which uses a GPU whenever it can see one.
- `faster-whisper` installs the CPU `onnxruntime`, which can shadow the GPU
  build when `local` and `separation-gpu` are installed together.
- Separation can remove quiet speech. Compare results before relying on it.

## Configuration

Use `VidaConfig` or environment variables. [`.env.example`](.env.example)
describes each one.

| Variable | Default | Meaning |
|---|---|---|
| `VIDA_ASR_MODEL` | backend default | ASR model |
| `VIDA_ASR_PROVIDER_OPTIONS` | none | JSON of per-provider transcription options |
| `VIDA_ASR_AUDIO_FILTER` | denoise chain | ffmpeg filter during extraction; empty disables |
| `VIDA_ASR_ADAPTIVE_DENOISE` | `false` | Build the chain from the measured noise floor |
| `VIDA_ASR_NOISE_SAMPLE_SECONDS` | `120` | Audio sampled for that measurement |
| `VIDA_ASR_GLOSSARY` | none | Comma-separated vocabulary |
| `VIDA_ASR_DIALOGUE_FILTER` | none | ffmpeg filter in the source channel layout |
| `VIDA_ASR_DETECT_SECONDS` | `30` | Audio sampled to detect language; `0` disables |
| `VIDA_ASR_SPEECH_ISOLATION` | `false` | Transcribe the separated vocals |
| `VIDA_ASR_ISOLATION_MODEL` | BS-RoFormer | `audio-separator` model filename |
| `VIDA_ASR_ISOLATION_MODEL_DIR` | `~/.cache/vida/separator-models` | Model weights |
| `VIDA_ASR_ISOLATION_PREFILTER` | none | ffmpeg filter before separation |
| `VIDA_ASR_ISOLATION_FILTER` | highpass + loudnorm | ffmpeg filter on the vocals; empty disables |
| `VIDA_ASR_ISOLATION_CHUNK_SECONDS` | `600` | Separate long audio in pieces; `0` disables |
| `VIDA_ASR_CHUNK_SECONDS` | `600` | Audio longer than this is split |
| `VIDA_ASR_SILENCE_AWARE_CHUNKING` | `false` | Split in pauses |
| `VIDA_ASR_CHUNK_BOUNDARY_SEARCH` | `3` | Seconds searched around a boundary |
| `VIDA_ASR_CONCURRENCY` | `8` | Chunks transcribed at once |
| `VIDA_TRANSLATION_BATCH_SIZE` | `40` | Segments per translation call |
| `VIDA_TRANSLATION_CONCURRENCY` | `8` | Translation batches in flight |
| `VIDA_ANALYSIS_CONCURRENCY` | `5` | Video clips analyzed at once |
| `VIDA_WORK_DIR` | temp dir | Scratch files |

## Errors

Every error derives from `vida.common.VidaError`, including
`ConfigurationError` (missing key or backend) and `MediaError` (unreadable file
or no audio track).

## Agent

```python
from vida.agent import VidaAgent

async with VidaAgent() as agent:
    print(await agent.run("What is said in demo.mp4? Give me the Spanish too."))
```

## Demo app

A [FastAPI backend](backend/README.md) and a [Next.js UI](frontend/README.md).

```bash
make up      # http://localhost:3000 and :8000
make dev     # with hot reload
make down
```

## Documentation

| Goal | Read |
|---|---|
| Install packages or a checkout | [docs/install.md](docs/install.md) |
| Develop and add a package | [docs/develop.md](docs/develop.md) |
| Release | [docs/publishing.md](docs/publishing.md) |
| Understand the design | [docs/implementation.md](docs/implementation.md) |

## License

MIT
