#!/usr/bin/env python3
"""
Transcribe a local audio file with the Google Cloud Speech-to-Text API.

Examples:
    python transcribe.py samples/he_speech_demo.wav
    python transcribe.py samples/en_speech_demo.wav --language en-US
    python transcribe.py call.wav --model telephony --credentials ./credentials.json
"""
from __future__ import annotations

import argparse
import os
import sys
import wave
from pathlib import Path

# Synchronous recognition only accepts up to ~60 seconds / 10 MB of inline audio.
MAX_SYNC_SECONDS = 60


def wav_info(path: Path) -> tuple[int, int, float] | None:
    """Return (sample_rate, channels, duration_seconds) for WAV files, else None."""
    try:
        with wave.open(str(path), "rb") as wf:
            return wf.getframerate(), wf.getnchannels(), wf.getnframes() / wf.getframerate()
    except (wave.Error, EOFError):
        return None


def transcribe(path: Path, language: str, model: str, punctuation: bool) -> list[str]:
    from google.cloud import speech  # imported lazily so --help works without the SDK

    info = wav_info(path)
    config_kwargs = dict(
        language_code=language,
        model=model,
        enable_automatic_punctuation=punctuation,
    )
    if info:
        rate, channels, duration = info
        # LINEAR16 WAV: the API reads encoding/sample rate from the header,
        # but stating them explicitly gives clearer errors.
        config_kwargs.update(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=rate,
            audio_channel_count=channels,
        )
        if duration > MAX_SYNC_SECONDS:
            raise SystemExit(
                f"error: audio is {duration:.0f}s long; synchronous recognition supports up to "
                f"{MAX_SYNC_SECONDS}s. Split the file or upload it to Cloud Storage and use "
                "long_running_recognize."
            )

    client = speech.SpeechClient()
    response = client.recognize(
        config=speech.RecognitionConfig(**config_kwargs),
        audio=speech.RecognitionAudio(content=path.read_bytes()),
    )
    return [r.alternatives[0].transcript for r in response.results if r.alternatives]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Transcribe an audio file with Google Cloud Speech-to-Text.")
    parser.add_argument("audio", type=Path, help="audio file (WAV/LINEAR16 recommended, max 60 seconds)")
    parser.add_argument("-l", "--language", default="he-IL",
                        help="BCP-47 language code, e.g. he-IL, en-US (default: he-IL)")
    parser.add_argument("-m", "--model", default="telephony",
                        help="recognition model: telephony (8 kHz phone audio), default, latest_short, ... "
                             "(default: telephony)")
    parser.add_argument("-c", "--credentials", type=Path,
                        help="service-account JSON key (default: $GOOGLE_APPLICATION_CREDENTIALS)")
    parser.add_argument("--no-punctuation", action="store_true", help="disable automatic punctuation")
    args = parser.parse_args(argv)

    if args.credentials:
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(args.credentials)
    if not args.audio.is_file():
        print(f"error: file not found: {args.audio}", file=sys.stderr)
        return 1

    lines = transcribe(args.audio, args.language, args.model, not args.no_punctuation)
    if not lines:
        print("(no speech recognized)")
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
