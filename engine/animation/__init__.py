from math import cos, pi, sin

import numpy as np

from ..characters import pose
from ..core import V, ease, lerp, rot, up


def steps(phase, at, heading=None, contact=1.0):
    # A foot stays on a single tread until the other foot has landed.
    feet = []
    for d in (-1, 1):
        offset = (d + 1) // 2
        n = 2 * int(np.floor((phase - offset) / 2)) + offset
        w = ease(contact, 2, phase - n)
        a, b = at(n, d), at(n + 2, d)
        pitch = () if heading is None else (rot(lerp(heading(n), heading(n + 2), w)),)
        feet.append(
            (
                lerp(a, b, w) + up * ((0.28 if contact == 1 else 0.54) * sin(w * pi)),
                n if phase - n <= contact else None,
                *pitch,
            )
        )
    return feet


def turn(t, start, end, yaw0, yaw1):
    return lerp(yaw0, yaw1, ease(start, end, t))


def gesture(t, start, end):
    return sin(pi * ease(start, end, t))


def walk(m, t, spec, origin, yaw=0, stride=0.85, cadence=2.3, running=False, wave=0, **pose_args):
    phase = t * cadence
    A = rot(yaw)

    def at(j, d):
        return origin + A @ V(0.17 * d, 0, (j + 0.5) * stride)

    feet = steps(phase, at, contact=0.69 if running else 1.0)
    o = origin + A[:, 2] * phase * stride
    swing = cos(phase * pi)
    hands = [
        o + A @ V(0.476 * d, 1.52 + 0.22 * running + 0.13 * swing**2, 0.12 + d * swing * 0.48)
        for d in (-1, 1)
    ]
    hands[1] = lerp(hands[1], o + A @ V(0.75 + 0.14 * sin(t * 16), 2.71, 0.32), wave)
    return pose(
        m,
        t,
        spec,
        o,
        yaw,
        feet=feet,
        hands=hands,
        bob=(0.14 if running else 0.07) * sin(phase * pi) ** 2,
        lean=0.16 if running else 0.043,
        bank=0.054 * swing,
        **pose_args,
    )
