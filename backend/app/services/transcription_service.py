"""
Transcription via OpenAI Whisper, with lightweight speaker-change heuristics
producing timestamped, speaker-labeled, punctuated segments and a confidence
score. Whisper itself doesn't do speaker diarization, so segments are grouped
using pause-based speaker-turn heuristics; for production-grade diarization,
swap in pyannote.audio behind this same interface.
"""
import logging

import whisper

from app.core.config import settings

logger = logging.getLogger(__name__)

_model_cache: dict[str, "whisper.Whisper"] = {}


def _get_model():
    name = settings.WHISPER_MODEL
    if name not in _model_cache:
        logger.info("Loading Whisper model '%s'...", name)
        _model_cache[name] = whisper.load_model(name)
    return _model_cache[name]


class TranscriptionService:
    def transcribe(self, audio_path: str) -> dict:
        """
        Returns:
        {
            "full_text": str,
            "language": str,
            "average_confidence": float,
            "segments": [{"speaker": str, "start": float, "end": float,
                           "text": str, "confidence": float}, ...]
        }
        """
        model = _get_model()
        result = model.transcribe(audio_path, verbose=False, word_timestamps=False)

        segments = []
        confidences = []
        current_speaker_idx = 0
        last_end = 0.0
        SPEAKER_GAP_THRESHOLD_SECONDS = 2.5

        for seg in result.get("segments", []):
            # crude speaker-turn heuristic: a long silence gap suggests a new speaker
            if seg["start"] - last_end > SPEAKER_GAP_THRESHOLD_SECONDS:
                current_speaker_idx = (current_speaker_idx + 1) % 2

            # Whisper doesn't return per-segment confidence directly; derive
            # a proxy from avg_logprob (higher/closer to 0 = more confident)
            avg_logprob = seg.get("avg_logprob", -0.5)
            confidence = max(0.0, min(1.0, 1.0 + avg_logprob))
            confidences.append(confidence)

            segments.append({
                "speaker": f"SPEAKER_{current_speaker_idx:02d}",
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "text": seg["text"].strip(),
                "confidence": round(confidence, 3),
            })
            last_end = seg["end"]

        full_text = " ".join(s["text"] for s in segments)
        avg_confidence = sum(confidences) / len(confidences) if confidences else None

        return {
            "full_text": full_text,
            "language": result.get("language"),
            "average_confidence": avg_confidence,
            "segments": segments,
        }
