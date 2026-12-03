"""Speech isolation: wiring and failure modes, with the model stubbed out."""

import sys

import pytest

from vida.client import Vida
from vida.common.config import DEFAULT_ISOLATION_FILTER, ASRConfig, VidaConfig
from vida.common.errors import ConfigurationError, MediaError, MissingDependencyError
from vida.common.types import MediaInfo
from vida.separation.isolator import SpeechIsolator

MEDIA = MediaInfo(path="v.mp4", duration=10.0, size_mb=1.0, has_audio=True)


class FakeSeparator:
    instances: list = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.output_dir = kwargs["output_dir"]
        self.model_instance = None
        FakeSeparator.instances.append(self)

    def load_model(self, model_filename):
        self.model = model_filename

    def separate(self, path):
        return ["vocals.flac"]


@pytest.fixture
def fake(monkeypatch):
    FakeSeparator.instances = []
    monkeypatch.setattr("vida.separation.isolator._separator_class", lambda: FakeSeparator)
    monkeypatch.setattr("vida.separation.isolator.shutil.which", lambda _: "/usr/bin/ffmpeg")


def test_isolation_is_off_by_default(monkeypatch):
    monkeypatch.delenv("VIDA_ASR_SPEECH_ISOLATION", raising=False)
    assert ASRConfig().speech_isolation is False


async def test_model_is_loaded_once_and_follows_the_output_dir(fake, tmp_path):
    isolator = SpeechIsolator("m.ckpt")
    first = await isolator.isolate("a.flac", str(tmp_path / "one"))
    second = await isolator.isolate("b.flac", str(tmp_path / "two"))

    assert len(FakeSeparator.instances) == 1
    assert first == str(tmp_path / "one" / "vocals.flac")
    assert second == str(tmp_path / "two" / "vocals.flac")
    assert FakeSeparator.instances[0].kwargs["output_single_stem"] == "Vocals"


async def test_missing_package_names_both_extras(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "audio_separator.separator", None)
    with pytest.raises(MissingDependencyError) as caught:
        await SpeechIsolator().isolate("a.flac", str(tmp_path))
    assert "separation-cpu" in str(caught.value)
    assert "separation-gpu" in str(caught.value)


async def test_missing_system_ffmpeg_is_explained(fake, monkeypatch, tmp_path):
    monkeypatch.setattr("vida.separation.isolator.shutil.which", lambda _: None)
    with pytest.raises(ConfigurationError, match="ffmpeg and ffprobe on PATH"):
        await SpeechIsolator().isolate("a.flac", str(tmp_path))


async def test_audio_is_extracted_raw_separated_then_filtered(monkeypatch, tmp_path):
    calls = []

    async def _mix(src, out, **kwargs):
        calls.append(("mix", src, kwargs["audio_filter"]))
        return out

    async def _isolate(self, path, out_dir):
        calls.append(("isolate", path))
        return "vocals.flac"

    async def _final(src, out, **kwargs):
        calls.append(("final", src, kwargs["audio_filter"]))
        return out

    monkeypatch.setattr("vida.client.core.extract_mix", _mix)
    monkeypatch.setattr("vida.client.core.extract_audio", _final)
    monkeypatch.setattr(SpeechIsolator, "isolate", _isolate)
    config = ASRConfig(
        speech_isolation=True, isolation_prefilter=None, isolation_filter=DEFAULT_ISOLATION_FILTER
    )

    out = await Vida(VidaConfig(asr=config))._audio_for(MEDIA, str(tmp_path))

    assert out == str(tmp_path / "v.flac")
    assert calls == [
        ("mix", "v.mp4", None),
        ("isolate", str(tmp_path / "v.mix.flac")),
        ("final", "vocals.flac", DEFAULT_ISOLATION_FILTER),
    ]


async def test_no_audio_track_is_rejected(tmp_path):
    vida = Vida(VidaConfig(asr=ASRConfig(speech_isolation=True)))
    silent = MEDIA.model_copy(update={"has_audio": False})
    with pytest.raises(MediaError, match="no audio track"):
        await vida._audio_for(silent, str(tmp_path))
