# Google Speech-to-Text Transcription

A small command-line tool that transcribes a local audio file using the
[Google Cloud Speech-to-Text API](https://cloud.google.com/speech-to-text).
Tuned by default for **Hebrew telephone recordings** (8 kHz, `telephony` model), but works with any supported language.

## Features

- Transcribe a local WAV file in one command
- Any language supported by Google (`he-IL`, `en-US`, ...)
- Telephony-optimized model by default - great for voicemail and call recordings
- Automatic punctuation
- Reads sample rate / channels from the WAV header (no hard-coded values)
- Sample recordings included (`samples/`)

## Prerequisites

1. A Google Cloud project with the **Cloud Speech-to-Text API** enabled
2. A service account with a JSON key:
   - Console -> **IAM & Admin** -> **Service Accounts** -> select/create an account
   - **Keys** -> **Add key** -> **Create new key** -> **JSON**
   - Save the file as `credentials.json` in the project folder
     (it is listed in `.gitignore` - **never commit it**). See `credentials.example.json` for the expected format.
3. Python 3.10+

## Installation

```bash
git clone https://github.com/lidorkahalani/google-speech-to-text-transcription.git
cd google-speech-to-text-transcription
pip install -r requirements.txt
```

## Usage

```bash
# Hebrew (default)
python transcribe.py samples/he_speech_demo.wav --credentials credentials.json

# English
python transcribe.py samples/en_speech_demo.wav --language en-US --credentials credentials.json

# or set the key once for the session
export GOOGLE_APPLICATION_CREDENTIALS=$PWD/credentials.json   # Windows: set GOOGLE_APPLICATION_CREDENTIALS=...
python transcribe.py samples/he_speech_demo_2.wav
```

| Option | Default | Description |
|---|---|---|
| `-l, --language` | `he-IL` | BCP-47 language code |
| `-m, --model` | `telephony` | Recognition model (`telephony`, `default`, `latest_short`, ...) |
| `-c, --credentials` | `$GOOGLE_APPLICATION_CREDENTIALS` | Path to the service-account JSON key |
| `--no-punctuation` | off | Disable automatic punctuation |

## Limitations

Synchronous recognition accepts up to **60 seconds** of audio. For longer recordings, upload the file to
Cloud Storage and use `long_running_recognize`.

## Related

- [freepbx-voicemail-transcription](https://github.com/lidorkahalani/freepbx-voicemail-transcription) -
  attaches a Google transcription to FreePBX voicemail emails.

## License

[MIT](LICENSE)
