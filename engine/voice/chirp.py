"""Google Cloud Chirp 3 HD narration with local English word alignment."""
import base64
import json
import os
import shutil
import subprocess
import wave
from difflib import SequenceMatcher
from http.client import HTTPSConnection
from pathlib import Path
from tempfile import TemporaryDirectory

from . import _store, _validate

DEFAULT_VOICE = "en-US-Chirp3-HD-Achernar"


def _api(path, payload=None):
    project = os.getenv("GOOGLE_TTS_PROJECT", "").strip()
    if not project:
        raise ValueError("Set GOOGLE_TTS_PROJECT in .env for Cloud Text-to-Speech")
    token = subprocess.check_output(
        ["gcloud", "auth", "application-default", "print-access-token"], text=True, timeout=60
    ).strip()
    conn = HTTPSConnection("texttospeech.googleapis.com", timeout=120)
    try:
        conn.request("POST" if payload else "GET", "/v1/" + path,
                     body=json.dumps(payload).encode() if payload else None,
                     headers={"Authorization": "Bearer " + token, "X-Goog-User-Project": project,
                              "Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Google TTS returned HTTP {response.status} {response.reason}. "
                               "Check application-default login, project, API and voice.")
        return json.load(response)
    finally:
        conn.close()


def voices():
    for voice in _api("voices")["voices"]:
        name = voice["name"]
        if name.startswith("en-") and "-Chirp3-HD-" in name:
            yield name, voice.get("ssmlGender", "")


def _align(script, segments, duration):
    """Anchor script words to Whisper starts, interpolating gaps such as '3 HD' vs '3HD'."""
    tokens = script.split()
    spoken = [s for s in segments if s["text"].strip()]
    if not tokens or not spoken or duration <= 0:
        raise ValueError("No speech to align")

    def normalize(word):
        return "".join(c for c in word.casefold() if c.isalnum())

    matcher = SequenceMatcher(None, [normalize(t) for t in tokens],
                              [normalize(s["text"]) for s in spoken], autojunk=False)
    if matcher.ratio() < 0.55 and "".join(matcher.a) != "".join(matcher.b):
        raise ValueError("Whisper transcript differs too much from the script to time captions")
    starts = [None] * len(tokens)
    starts[0] = max(0, spoken[0]["offsets"]["from"] / 1000)
    last = starts[0]
    end = min(duration, spoken[-1]["offsets"]["to"] / 1000)
    if end <= last:
        raise ValueError("Invalid speech duration")
    for tag, i, stop, j, _ in matcher.get_opcodes():
        # A substituted or merged phrase still has a known first word onset.
        if tag not in ("equal", "replace"):
            continue
        size = stop - i if tag == "equal" else 1
        for k in range(size):
            time = spoken[j + k]["offsets"]["from"] / 1000
            if i + k and last < time < end:
                starts[i + k] = last = time
    starts.append(end)
    left = 0
    for right, time in enumerate(starts):
        if time is not None and right > left:
            for i in range(left + 1, right):
                starts[i] = starts[left] + (time - starts[left]) * (i - left) / (right - left)
            left = right
    return _validate([dict(w=t, s=starts[i], e=starts[i + 1]) for i, t in enumerate(tokens)])


def _timings(audio, text, model):
    from ..audio import ffmpeg

    with TemporaryDirectory() as tmp:
        wav = Path(tmp) / "speech.wav"
        subprocess.run([ffmpeg(), "-v", "error", "-i", "pipe:0", "-ar", "16000", "-ac", "1", str(wav)],
                       input=audio, check=True)
        with wave.open(str(wav)) as stream:
            duration = stream.getnframes() / stream.getframerate()
        output = Path(tmp) / "words"
        subprocess.run(["whisper-cli", "-ng", "-np", "-m", str(model), "-f", str(wav),
                        "-ml", "1", "-sow", "-oj", "-of", str(output)],
                       stdout=subprocess.DEVNULL, check=True)
        segments = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))["transcription"]
        return _align(text, segments, duration)


def synthesize(folder, text, voice=DEFAULT_VOICE, speed=1.0):
    if not text.strip() or len(text.encode()) > 5000:
        raise ValueError("Chirp needs 1 to 5000 UTF-8 bytes of narration")
    if not 0.7 <= speed <= 1.2:
        raise ValueError("Provide speed 0.7 to 1.2")
    language, _, name = voice.partition("-Chirp3-HD-")
    if not language.startswith("en-") or not name:
        raise ValueError("Choose an English Chirp 3 HD voice from 'engine voices --provider chirp'")
    model = Path(os.getenv("WHISPER_MODEL") or ".cache/ggml-base.en.bin").expanduser()
    if not shutil.which("whisper-cli") or not model.is_file():
        raise ValueError("Install whisper-cli and set WHISPER_MODEL to a local model (see README)")
    data = _api("text:synthesize", {
        "input": {"text": text},
        "voice": {"languageCode": language, "name": voice},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": speed},
    })
    audio = base64.b64decode(data["audioContent"], validate=True)
    if not audio:
        raise ValueError("Google returned empty audio")
    _store(folder, audio, _timings(audio, text, model))
