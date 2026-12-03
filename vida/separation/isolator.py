"""Speech isolation: pull the vocal stem out of a mix before transcription.

The denoise chain in :mod:`vida.media.audio` removes steady noise; it cannot
remove music or effects that share the speech band. A source-separation model
can, via the optional ``audio-separator`` package.

The model gets the mix as untouched as possible — stereo, 44.1 kHz, full band —
because that is what separation models are trained on. Downmixing, resampling
and levelling all happen *afterwards*, to the vocal stem.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import threading

from vida.common.config import DEFAULT_ISOLATION_MODEL
from vida.common.errors import ConfigurationError, MediaError, MissingDependencyError

__all__ = ["SpeechIsolator", "SEPARATION_SAMPLE_RATE"]

SEPARATION_SAMPLE_RATE = 44_100
"""What the vocal separation models are trained on."""

_INSTALL_HINT = (
    "Install one of: pip install 'vida-sdk[separation-cpu]' (CPU) "
    "or pip install 'vida-sdk[separation-gpu]' (NVIDIA GPU)"
)


def _separator_class():
    try:
        from audio_separator.separator import Separator
    except ImportError as exc:
        raise MissingDependencyError(
            "audio-separator", "separation-cpu", hint=_INSTALL_HINT
        ) from exc
    return Separator


class SpeechIsolator:
    """A lazily loaded separation model, reused across files.

    Loading the weights costs far more than separating a short clip, so one
    instance is held for the life of the client. Calls are serialised: the
    underlying object keeps per-run state (its output directory among it), and
    two models' worth of activations will not fit on a small GPU anyway.
    """

    def __init__(
        self,
        model: str = DEFAULT_ISOLATION_MODEL,
        *,
        model_dir: str | None = None,
        chunk_seconds: float = 600.0,
    ) -> None:
        self.model = model
        self.model_dir = model_dir or os.path.join(
            os.path.expanduser("~"), ".cache", "vida", "separator-models"
        )
        self.chunk_seconds = chunk_seconds
        self._separator = None
        # A thread lock rather than an asyncio one: the `*_sync` twins run a new
        # event loop per call, and the work happens on a worker thread anyway.
        self._lock = threading.Lock()

    async def isolate(self, audio_path: str, out_dir: str) -> str:
        """Write the vocal stem of ``audio_path`` into ``out_dir`` and return its path."""
        return await asyncio.to_thread(self._isolate, audio_path, out_dir)

    def _isolate(self, audio_path: str, out_dir: str) -> str:
        os.makedirs(out_dir, exist_ok=True)
        with self._lock:
            separator = self._load(out_dir)
            separator.output_dir = out_dir
            if separator.model_instance is not None:
                # The loaded model captured the directory at load time.
                separator.model_instance.output_dir = out_dir
            try:
                outputs = separator.separate(audio_path)
            except Exception as exc:
                raise MediaError(f"Speech isolation failed on {audio_path}: {exc}") from exc

        if not outputs:
            raise MediaError(
                f"Speech isolation produced no vocal stem for {audio_path}. "
                f"Check that {self.model!r} has a 'Vocals' output."
            )
        path = outputs[0]
        return path if os.path.isabs(path) else os.path.join(out_dir, path)

    def _load(self, out_dir: str):
        if self._separator is not None:
            return self._separator
        separator_class = _separator_class()
        # audio-separator shells out to a literal `ffmpeg`, so the
        # imageio-ffmpeg binary the rest of the SDK can fall back to is no use.
        # Its chunked path also needs `ffprobe`, which imageio-ffmpeg never ships.
        needed = ("ffmpeg", "ffprobe") if self.chunk_seconds > 0 else ("ffmpeg",)
        missing = [name for name in needed if not shutil.which(name)]
        if missing:
            raise ConfigurationError(
                f"Speech isolation needs {' and '.join(missing)} on PATH (audio-separator "
                "does not use the bundled binary). Install it, e.g. apt install ffmpeg / "
                "brew install ffmpeg."
            )
        try:
            separator = separator_class(
                model_file_dir=self.model_dir,
                output_dir=out_dir,
                output_format="FLAC",
                output_single_stem="Vocals",
                sample_rate=SEPARATION_SAMPLE_RATE,
                use_soundfile=True,
                # Long files are separated in pieces so memory does not grow
                # with duration.
                chunk_duration=self.chunk_seconds if self.chunk_seconds > 0 else None,
            )
            separator.load_model(model_filename=self.model)
        except Exception as exc:
            raise MediaError(f"Could not load separation model {self.model!r}: {exc}") from exc
        self._separator = separator
        return separator
