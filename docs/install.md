# Install

## Packages

| Package | Import | Contains |
|---|---|---|
| `vida-common` | `vida.common` | Config, types, errors, OpenRouter client, subtitle export |
| `vida-media` | `vida.media` | ffmpeg: audio, frames, video segments, noise measurement |
| `vida-asr` | `vida.asr` | Speech-to-text backends and pipeline. Extras: `openai`, `local`, `cuda` |
| `vida-translate` | `vida.translate` | Translation |
| `vida-analyze` | `vida.analyze` | Visual analysis |
| `vida-separation` | `vida.separation` | Speech isolation. Extras: `cpu`, `gpu` |
| `vida-client` | `vida.client` | The `Vida` class and the `vida` command |
| `vida-agent` | `vida.agent` | LangGraph agent |
| `vida-sdk` | none | Installs everything above except the agent |

```bash
pip install vida-sdk
pip install vida-translate          # one module and what it depends on
uv tool install vida-client         # just the command line
```

`vida` is a namespace, so import from a module:

```python
from vida.client import Vida
from vida.common import ASRConfig, Transcript, VidaConfig, VidaError
```

## From a checkout

Needs [uv](https://docs.astral.sh/uv/).

```bash
make install                        # editable packages, dev tools, backend deps
```

Add an extra with, for example, `uv pip install -e '.[separation-gpu]'`.

## GPU for the local backend

```bash
pip install 'vida-sdk[local,cuda]'  # about 1.4 GB of NVIDIA wheels
```

`VIDA_LOCAL_DEVICE=auto|cuda|cpu` selects the device.
