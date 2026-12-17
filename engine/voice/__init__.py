import base64
import json
import math
import os
from http.client import HTTPSConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

from dotenv import load_dotenv


def key():
    load_dotenv(Path.cwd() / ".env")
    return os.environ.get("ELEVENLABS_API_KEY", "").strip()


def _api(path, payload=None, content_type="application/json"):
    token = key()
    if not token:
        raise ValueError("Set ELEVENLABS_API_KEY in the environment or ./.env")
    conn = HTTPSConnection("api.elevenlabs.io", timeout=120)
    try:
        conn.request(
            "GET" if payload is None else "POST",
            "/v1/" + path,
            body=json.dumps(payload) if isinstance(payload, dict) else payload,
            headers={"xi-api-key": token, "Content-Type": content_type},
        )
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"ElevenLabs returned HTTP {response.status} {response.reason}")
        return json.load(response)
    finally:
        conn.close()


def voices():
    return [(v["voice_id"], v["name"]) for v in _api("voices")["voices"]]


def _validate(words):
    if not isinstance(words, list):
        raise ValueError("Expected a JSON array of words")
    last = 0
    for w in words:
        if (
            not isinstance(w, dict)
            or not isinstance(w.get("w"), str)
            or not w["w"].strip()
            or any(not isinstance(w.get(k), (float, int)) for k in ("s", "e"))
            or not last <= w["s"] <= w["e"]
            or not math.isfinite(w["e"])
        ):
            raise ValueError(f"Invalid word timing at {last}s")
        last = w["e"]
    return words


def _words(alignment):
    words = []
    current = None
    for c, s, e in zip(
        alignment["characters"],
        alignment["character_start_times_seconds"],
        alignment["character_end_times_seconds"],
        strict=True,
    ):
        if c.isspace():
            current = None
        elif c:
            if current is None:
                current = dict(w="", s=s, e=e)
                words.append(current)
            current["w"] += c
            current["e"] = e
    if not words:
        raise ValueError("Voice response has no word times")
    return _validate(words)


def synthesize(folder, text, voice, model, speed):
    if not text.strip() or not 0.7 <= speed <= 1.2:
        raise ValueError("Provide nonempty text and speed 0.7 to 1.2")
    data = _api(
        f"text-to-speech/{quote(voice, safe='')}/with-timestamps",
        dict(text=text, model_id=model, voice_settings=dict(speed=speed)),
    )
    alignment = data.get("alignment") or data.get("normalized_alignment")
    if not alignment:
        raise ValueError("No character alignment returned")
    words = _words(alignment)
    audio = base64.b64decode(data["audio_base64"], validate=True)
    _store(folder, audio, words)


def transcribe(folder, source, text=None):
    """Use a supplied recording and keep its timing, even if a script differs."""
    import subprocess
    from uuid import uuid4

    from ..audio import ffmpeg

    audio = (
        source.read_bytes()
        if source.suffix.lower() == ".mp3"
        else subprocess.check_output(
            [ffmpeg(), "-v", "error", "-i", str(source), "-vn", "-b:a", "192k", "-f", "mp3", "-"]
        )
    )
    boundary = uuid4().hex
    body = (
        (
            f'--{boundary}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v2\r\n'
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="voice.mp3"\r\n'
            "Content-Type: audio/mpeg\r\n\r\n"
        ).encode()
        + audio
        + f"\r\n--{boundary}--\r\n".encode()
    )
    data = _api("speech-to-text", body, "multipart/form-data; boundary=" + boundary)
    words = _validate(
        [dict(w=w["text"], s=w["start"], e=w["end"]) for w in data["words"] if w["type"] == "word"]
    )
    if not words:
        raise ValueError("No words found in recording")
    if text:
        if len(text.split()) != len(words):
            raise ValueError("Script and transcript word counts differ. Omit --text to use the transcript.")
        for w, token in zip(words, text.split()):
            w["w"] = token
    _store(folder, audio, words)


def _store(folder, audio, words):
    folder.mkdir(exist_ok=True, parents=True)
    if not audio:
        raise ValueError("Empty audio")
    with TemporaryDirectory(dir=folder) as temp:
        tmp = Path(temp)
        (tmp / "voice.mp3").write_bytes(audio)
        (tmp / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
        for f in ("voice.mp3", "words.json"):
            (tmp / f).replace(folder / f)
    print(f"{len(words)} words through {words[-1]['e']:.3f}s")
