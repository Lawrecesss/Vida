"""Shared configuration, data types, errors, the OpenRouter client and subtitle export."""

from __future__ import annotations

from vida.common.config import AnalysisConfig, ASRConfig, TranslationConfig, VidaConfig
from vida.common.errors import (
    AnalysisError,
    ConfigurationError,
    FFmpegNotFoundError,
    MediaError,
    MissingDependencyError,
    TranscriptionError,
    TranslationError,
    VidaError,
)
from vida.common.subtitles import format_timestamp, save_transcript, to_srt, to_vtt
from vida.common.types import (
    Analysis,
    MediaInfo,
    Segment,
    SegmentAnalysis,
    Transcript,
    VideoInsight,
)

__all__ = [
    "VidaConfig",
    "ASRConfig",
    "TranslationConfig",
    "AnalysisConfig",
    "Transcript",
    "Segment",
    "Analysis",
    "SegmentAnalysis",
    "MediaInfo",
    "VideoInsight",
    "format_timestamp",
    "to_srt",
    "to_vtt",
    "save_transcript",
    "VidaError",
    "ConfigurationError",
    "MissingDependencyError",
    "MediaError",
    "FFmpegNotFoundError",
    "TranscriptionError",
    "TranslationError",
    "AnalysisError",
]
