import re
import shutil
import subprocess
from math import ceil, pi, sin

import numpy as np


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    from imageio_ffmpeg import get_ffmpeg_exe

    return get_ffmpeg_exe()


def _meter(inputs, pcm=None):
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-nostats",
        "-xerror",
        *inputs,
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    report = subprocess.run(cmd, input=pcm, capture_output=True, check=True).stderr.decode(errors="replace")
    lufs = float(re.findall(r"I:\s+(-?[.\d]+) LUFS", report)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", report)[-1])
    if not np.isfinite(peak):
        raise ValueError("No audible programme")
    return lufs, peak


def mix(scene, voice, frames, path):
    from scipy.io.wavfile import write
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from scipy.signal import butter, sosfilt

    sr = 48000
    rng = np.random.default_rng(1408)
    r = rng.uniform
    out = np.zeros((round(scene.length * scene.fps) * (sr // scene.fps), 2))

    def clock(sec):
        return np.arange(int(sr * sec)) / sr

    def band(t, lo, hi):
        s = sosfilt(butter(2, [lo, hi], fs=sr, btype="band", output="sos"), rng.normal(size=len(t)))
        return s / s.std()

    def osc(t, f):
        return np.sin(np.cumsum(np.broadcast_to(f, t.shape)) * 2 * pi / sr)

    def gate(t, a, d):
        return (1 - np.exp(-t / a)) * np.exp(-t / d)

    def put(at, s, pan=0):
        i = round(sr * at)
        j = min(len(out) - i, len(s))
        if j <= 0 or i + j <= 0:
            return
        q = s[:j, None] * np.sqrt([0.5 - 0.46 * pan, 0.5 + 0.46 * pan])
        out[max(i, 0) : i + j] += q[max(-i, 0) :]

    def rush(at, sec, lo, hi, vol, pan, a=0.009):
        t = clock(sec * 5)
        put(at, vol * band(t, lo, hi) * gate(t, a, sec), pan)

    def passing(at, dur, pitch, vol):
        t = clock(dur)
        u = t / dur
        swoosh = band(t, 90, pitch) * 0.76 + band(t, pitch, 3900) * 0.195 + 0.22 * osc(t, 353 - 237 * u)
        env = np.exp(-(((u - 0.51) / 0.218) ** 2))
        for d in (-1, 1):
            put(at - dur / 2, vol * env * swoosh * (0.5 + d * (u - 0.5)), d)

    def note(at, f, v, d=0.097, pan=0):
        t = clock(6 * d)
        p = osc(t, f * (1 + 0.013 * np.exp(-66 * t))) + 0.35 * osc(t, 2.01 * f) + 0.14 * osc(t, 3.98 * f)
        put(at, p * v * gate(t, 0.003, d), pan)

    def thump(at, v):
        t = clock(1.8)
        put(at, v * (osc(t, 49 + 181 * np.exp(-27 * t)) + 0.32 * band(t, 32, 237)) * gate(t, 0.0013, 0.264))
        rush(at, 0.082, 143, 4056, v * 0.46, 0, 0.001)
        rush(at + 0.11, 0.29, 63, 899, v * 0.26, -0.37, 0.016)
        rush(at + 0.32, 0.227, 123, 1367, v * 0.15, 0.6, 0.046)

    def click(at, v=0.058, pan=0):
        note(at, 305, v, 0.032, pan)
        note(at, 1323, v * 0.35, 0.021, pan)
        rush(at, 0.017, 579, 4648, v * 0.69, pan, 0.0009)

    for at, cue in scene.cues:
        if cue == "step":
            click(at, 0.04)
            rush(at + 0.013, 0.044, 138, 1275, 0.039, 0.41)
        elif cue == "click":
            click(at)
        elif cue == "pass":
            passing(at, 0.76, 1124, 0.049)
        elif cue == "thump":
            thump(at, 0.156)
        elif cue == "chime":
            for f in (1643, 2537, 4813):
                note(at, f, 0.018, 0.081, 0.31)
        elif cue == "wind":
            for d in (-1, 1):
                rush(at, 1.56, 108, 975, 0.012, d, 0.25)
        elif cue == "ski":
            for d in (-1, 1):
                t = clock(2.4)
                h = 0.018 * band(t, 397, 1291) + 0.016 * band(t, 1606, 7227) + 0.007 * band(t, 6232, 11830)
                e = np.sin(pi * t / 2.4) ** 1.1 * (0.7 + 1.06 * np.exp(-(((t - 1.6) / 0.28) ** 2)))
                put(at, h * e * (1 + 0.31 * band(t, 27, 83)), d)
        elif cue == "crack":
            for i in range(34):
                dt = 0 if i == 0 else r(0.022, 0.69)
                pan = sin(dt * 24) * 0.88
                v = 0.097 if not i else r(0.006, 0.039)
                rush(at + dt, 0.022, 1172, 9237, v, pan, 0.0004)
                rush(at + dt, 0.062, 172, 1112, v * 0.92, pan, 0.0008)
                t = clock(0.18)
                put(at + dt, osc(t, r(370, 816) * np.exp(-8 * t)) * v * gate(t, 0.001, 0.031), pan)
        elif cue == "rumble":
            for d in (-1, 1):
                t = clock(3.68)
                env = np.interp(
                    t,
                    [0, 0.4, 0.65, 1.34, 1.81, 2.24, 2.72, 2.97, 3.55],
                    [0, 0.21, 0.76, 1.23, 0.87, 0.49, 0.9, 0.29, 0],
                )
                snow = (
                    0.045 * band(t, 33, 92)
                    + 0.023 * band(t, 93, 298)
                    + 0.012 * band(t, 310, 910)
                    + 0.006 * band(t, 2107, 6729)
                )
                put(at, env * snow * (1 + 0.16 * band(t, 11, 32)), d)
                for i in range(18):
                    rush(at + r(0.27, 1.76), r(0.043, 0.16), 57, 230, r(0.009, 0.058), d)
        else:
            raise ValueError(f"Unknown sound cue: {cue}")
    for dt, g in [(0.067, 0.098), (0.139, 0.086), (0.231, 0.039)]:
        i = int(sr * dt)
        out[i:] += out[:-i, ::-1] * g
    # Short pizzicato waltz.
    foley = out.copy()
    out.fill(0)
    chords = [
        [50, 57, 62, 66, 69],
        [45, 52, 61, 64, 69],
        [47, 54, 62, 66, 71],
        [43, 50, 59, 62, 67],
        [50, 57, 62, 66, 69],
        [43, 50, 59, 62, 67],
        [45, 52, 61, 64, 67],
        [50, 57, 62, 66, 69],
    ]
    melody = [2, 4, 3, 2, 3, 4, 2, 3, 4, 3, 2, 3, 4, 3, 2, 4]
    hz = lambda n: 440 * 2 ** ((n - 69) / 12)
    for bar in range(ceil(scene.length)):
        chord = chords[bar % 8]
        vol = 0.0131
        note(bar, hz(chord[0]), vol * 1.52, 0.157, -0.13)
        for j in [1, 2]:
            for n in chord[2:]:
                note(bar + j / 3, hz(n), vol * 0.441, 0.068, 0.37)
        for j in range(2 if bar % 4 == 0 else 1):
            n = chord[melody[(bar * 2 + j) % 16]]
            note(bar + j * 0.5, hz(n + 12), vol * 0.671, 0.117, -0.31)

    out *= 2.89 * scene.music
    out += foley
    cmd = [
        ffmpeg(),
        "-v",
        "error",
        "-i",
        str(voice),
        "-ss",
        str(scene.audio_start),
        "-t",
        str(scene.length),
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-f",
        "f32le",
        "-",
    ]
    vo = np.frombuffer(subprocess.check_output(cmd), "<f4")[: len(out)]
    out[: len(vo)] += vo[:, None]
    out = out[frames.start * (sr // scene.fps) : frames.stop * (sr // scene.fps)]
    fade = min(2400, len(out))
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    # Limiting a very dynamic voice can pull the whole mix below target.
    for attempt in range(3):
        level, _ = _meter(["-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-"], out.astype("<f4").tobytes())
        if attempt and abs(level + 14) <= 0.5:
            break
        if level > -70:
            out *= 10 ** ((-14 - level) / 20)
        peaks = maximum_filter1d(np.max(abs(out), axis=1), 1201)
        out *= uniform_filter1d(np.minimum(1, 0.75 / np.maximum(peaks, 0.0001)), 741)[:, None]
    write(path, sr, (out * 32767).astype("<i2"))
