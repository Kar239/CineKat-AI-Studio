# CineKat AI Studio — starter v0.1
Local-only mobile-friendly Flask interface. Requires Python 3.10+ and FFmpeg on PATH.

Run `python -m pip install -r requirements.txt` then `python app.py`. Open http://127.0.0.1:8000 on the same computer. In Codespaces use a private forwarded port and launch `flask --app app run --host 0.0.0.0 --port 8000`. Do not expose publicly: no authentication or job isolation yet.

Implemented: concatenate up to 12 video clips (first 120 seconds each), normalize to landscape or portrait, optional narration replacing original audio, first-60-second portrait export. No intelligent scene selection; original clip audio is intentionally removed. Upload limit 150 MB. Synchronous rendering is intended for small tests only.

Planned: reference style analysis, Telugu TTS, Whisper subtitles, thumbnails, SEO, intelligent Shorts, authenticated mobile deployment. No paid services required for local starter. Use authorized assets only. Never commit credentials or media.
