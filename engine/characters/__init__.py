from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import ImageColor
from scipy.interpolate import PchipInterpolator

from ..core import V, align, lathe, lerp, roll, rot, tilt, unit, up
from .presets import _EXPRESSIONS, _STYLES
from .presets import CharacterSpec as CharacterSpec


@lru_cache(None)
def _rgb(value):
    return np.array(ImageColor.getrgb(value)) / 255


def _material(m, spec, expression):
    who = _STYLES.index(spec.style)
    key = (spec, expression or spec.expression)
    if key not in m.materials:
        m.materials.append(key)
    return who, m.materials.index(key)


def _palette(m, cast):
    data = np.zeros((18, 9, 3), "f4")
    if len(m.materials) > len(data):
        raise ValueError("At most 18 distinct materials in one frame")
    for j, (spec, expression) in enumerate(m.materials):
        data[j, 0] = (
            _STYLES.index(spec.style),
            _EXPRESSIONS.index(expression),
            cast.index(spec) + 1 if spec in cast else 0,
        )
        data[j, 1:] = [
            _rgb(c)
            for c in (
                spec.skin,
                spec.body,
                spec.clothes,
                spec.hair,
                spec.hat,
                spec.cheek,
                spec.eyes,
                spec.mouth,
            )
        ]
    return data


@lru_cache(None)
def head_form():
    # Draw rings from chin to crown with a short flat, a rolling jaw and inset temples.
    a = np.linspace(0, pi, 47)
    y = -0.508 * np.cos(a)
    r = np.sqrt(
        PchipInterpolator(
            [-0.508, -0.502, -0.48, -0.435, -0.36, -0.25, -0.145, -0.06, 0.04, 0.16, 0.29, 0.43, 0.509],
            np.square([0, 0.094, 0.192, 0.287, 0.375, 0.455, 0.501, 0.513, 0.496, 0.464, 0.401, 0.262, 0]),
        )(y)
    )
    q = lathe(r, y, 73)
    q[:, :, 2] *= 0.974
    uv = q / V(0.51, 0.47, 0.49)
    return q, uv, np.exp(-(((y[:, None] + 0.208) / 0.154) ** 2))


def _skull(m, head, H, who, spec, slot):
    q, uv, cheek = head_form()
    view = H.T @ unit(m.eye - head)
    across = unit(V(view[2], 0, -view[0]))
    side = q @ across
    # Push out the receding cheek in profile, fading continuously through front view.
    turn = -view[0]
    bulge = cheek * (0.023 * turn + 0.011 * side + 0.034 * side * turn**2) + 0.007 * np.sin(
        8 * q[:, :, 1] + who
    ) * np.abs(side)
    p = q + bulge[:, :, None] * across
    p[:, :, 1] += 0.019 * q[:, :, 0] * sin(who * 2 + 0.6)

    p *= V(0.962 * spec.ratio / 1.05, 0.935, 0.962)
    m.add(p @ H.T + head, 4, slot, uv=uv)


def mitten(m, hand, elbow, d, B):
    arm = unit(hand - elbow)
    m.ball(hand, 0.083, 8, 2)
    m.ball(hand + B[:, 0] * (-0.064 * d) + B[:, 2] * 0.039, 0.042, 8, 2, n=10, m=7)
    m.ball(hand - 0.072 * arm, (0.071, 0.024, 0.071), 11, 1, align(arm), 12, 7)


def fringe(m, q, B, o, k, c):
    for j in range(6):
        a = lerp(q[-1, 0], q[-1, 1], (j + 0.5) / 6)
        b = a + unit(a - lerp(q[-2, 0], q[-2, 1], (j + 0.5) / 6)) * (0.084 + 0.016 * sin(4 * j))
        m.rod(o + B @ a, o + B @ b, 0.009, k, c, 7)


def outfit(m, hip, B, head, H, spec, expression=None):
    who, slot = _material(m, spec, expression)
    m.shape(
        hip,
        [0.001, 0.249, 0.327, 0.365, 0.382, 0.347, 0.33, 0.31, 0.23, 0.001],
        [0, 0.001, 0.02, 0.067, 0.135, 0.82, 0.954, 1.04, 1.09, 1.1],
        5,
        slot,
        B,
        49,
        0.81,
    )
    _skull(m, head, H, who, spec, slot)
    _winter(m, head, H, who, slot)


def _winter(m, head, H, who, slot):
    if who == 1:
        _hair(m, head, H, who, slot)
    elif who == 2:
        m.shape(
            head,
            [0.01, 0.50, 0.53, 0.52, 0.45, 0.27, 0.01],
            [0.148, 0.148, 0.23, 0.46, 0.548, 0.59, 0.594],
            6,
            slot,
            H,
            49,
        )
        m.shape(head, [0.01, 0.592, 0.613, 0.606, 0.01], [0.115, 0.115, 0.163, 0.252, 0.252], 7, slot, H, 49)
    else:
        m.shape(
            head,
            [0.02, 0.52, 0.513, 0.471, 0.403, 0.28, 0.13, 0.01],
            [0.206, 0.206, 0.31, 0.397, 0.47, 0.516, 0.531, 0.534],
            6,
            slot,
            H,
            61,
            0.913,
        )
        m.shape(
            head,
            [0.01, 0.563, 0.58, 0.58, 0.564, 0.42, 0.001],
            [0.154, 0.154, 0.184, 0.28, 0.293, 0.297, 0.297],
            7,
            slot,
            H,
            61,
            0.935,
        )
        m.ball(head + H @ V(-0.078, 0.529, 0), 0.071, 6, slot, H, 21, 15)


def _hair(m, head, H, who, slot):
    # A swept hairline that dips at the temples and wraps around the nape.
    a = np.linspace(0, 2 * pi, 81)
    side = 1 if who in (1, 5) else -1
    line = (
        0.295
        + 0.026 * np.cos(4 * a + 0.8 * side)
        - 0.305 * (1 - np.cos(a))
        - 0.12 * np.exp(-(((np.cos(a) - 0.34) / 0.14) ** 2))
    )
    angle = np.linspace(0, 1, 16)[:, None] * np.arccos(line / 0.53)
    q = np.stack(
        (0.546 * np.sin(angle) * np.sin(a), 0.535 * np.cos(angle), 0.525 * np.sin(angle) * np.cos(a)), 2
    )[::-1]
    q = np.concatenate((q[:1] * 0.865, q))
    m.add(q @ H.T + head, 6, slot, uv=q)


def pose(
    m,
    t,
    spec,
    o,
    yaw=0,
    turn=0,
    nod=0,
    lean=0,
    bank=0,
    feet=None,
    bob=0,
    hands=None,
    id=None,
    expression=None,
):
    who, slot = _material(m, spec, expression)
    o = np.asarray(o)
    A = rot(yaw)
    B = A @ roll(bank) @ tilt(lean)
    phase = min(who, 13)
    H = A @ rot(turn) @ roll(bank * 1.1 + 0.043 * sin(t * 4 + phase)) @ tilt(nod)
    L = {4: 1.184, 5: 1.59, 6: 1.48}.get(who, 1.36)
    w = {4: 0.50, 5: 0.31, 7: 0.417}.get(who, 0.36)
    hip = o + A @ V(0.031 * sin(t * 4 + phase), L + 0.014 * sin(t * 6 + phase) + bob, 0)
    head = hip + B @ V(0, 1.49, 0.082)
    m.shape(
        hip,
        w * V(0.009, 0.54, 0.78, 0.953, 1.056, 1.01, 0.934, 0.87, 0.61, 0.001),
        [0, 0.003, 0.026, 0.067, 0.25, 0.53, 0.9, 1.02, 1.1, 1.136],
        5,
        slot,
        B,
        33,
        0.84,
    )
    _skull(m, head, H, who, spec, slot)

    def h(x, y, z):
        return head + H @ V(x, y, z)

    def body(x, y, z):
        return hip + B @ V(x, y, z)

    if who == 13:
        a = np.linspace(0, 1.6 * pi, 24)
        q = np.stack(
            (
                0.095 - 0.094 * np.cos(a) * np.exp(-0.15 * a),
                0.574 + 0.087 * np.sin(a) * np.exp(-0.12 * a),
                a * 0,
            ),
            1,
        )
        prev = h(0, 0.448, 0)
        for p in q:
            tip = head + H @ p
            m.rod(prev, tip, 0.022, 17, slot, 9)
            m.ball(tip, 0.022, 17, slot, n=8, m=6)
            prev = tip
    elif who == 14:
        m.shape(
            head,
            [0.01, 0.5, 0.477, 0.39, 0.29, 0.145, 0.01],
            [0.199, 0.2, 0.323, 0.445, 0.501, 0.534, 0.54],
            6,
            slot,
            H,
            49,
        )
        m.shape(head, [0.01, 0.51, 0.51, 0.499, 0.01], [0.171, 0.171, 0.229, 0.311, 0.311], 7, slot, H, 49)
    elif who == 15:
        _hair(m, head, H, who, slot)
        for d in (-1, 1):
            m.ball(
                h(d * 0.185 + 0.041, 0.349 - 0.031 * d, 0.24),
                (0.277 - 0.046 * d, 0.129, 0.222),
                6,
                slot,
                H @ roll(-d * 0.364),
                33,
                17,
            )
    elif who == 16:
        pass
    elif who <= 2:
        _winter(m, head, H, who, slot)
    elif who == 4:
        m.shape(
            head,
            [0.01, 0.507, 0.518, 0.496, 0.438, 0.32, 0.19, 0.01],
            [0.152, 0.152, 0.234, 0.316, 0.426, 0.469, 0.487, 0.494],
            6,
            slot,
            H,
            41,
        )
        m.shape(
            head, [0.01, 0.54, 0.554, 0.548, 0.01], [0.084, 0.084, 0.147, 0.252, 0.256], 7, slot, H, 41, 0.93
        )
        a = np.linspace(0, 1, 18)
        p = np.stack((0.07 + 0.574 * a, 0.39 + 0.139 * np.sin(a * pi) - 0.155 * a, -0.05 * a), 1)
        ang = np.linspace(0, 2 * pi, 18)
        q = p[:, None, :] + ((0.216 * (1 - a) + 0.039) * np.minimum(1, a * 6))[:, None, None] * (
            np.stack((np.sin(a * 2.15), np.cos(a * 2.15), a * 0), 1)[:, None, :] * np.cos(ang)[None, :, None]
            + V(0, 0, 1) * np.sin(ang)[:, None]
        )
        q[0] = p[0]
        q[-1] = p[-1]
        m.add(q @ H.T + head, 6, slot, uv=q)
        pom = h(0.675, 0.192 + 0.052 * sin(16 * t), -0.039)
        m.ball(pom, 0.148, 7, slot, H)
        for j in range(10):
            m.ball(
                pom + H @ V(0.114 * cos(j * 0.628), 0.114 * sin(j * 0.628), 0.011), 0.048, 7, slot, H, 9, 7
            )
    elif who == 3:
        m.shape(
            head,
            [0.02, 0.478, 0.497, 0.462, 0.418, 0.274, 0.001],
            [0.144, 0.144, 0.276, 0.462, 0.599, 0.691, 0.737],
            6,
            slot,
            H,
            43,
        )
        m.ball(h(0, 0.213, 0.232), V(0.478, 0.057, 0.372), 7, slot, H, 39)
        for d in (-1, 1):
            m.ball(h(d * 0.46, 0.052, -0.023), V(0.059, 0.224, 0.205), 6, slot, H)
            m.ball(h(d * 0.492, 0.018, 0.015), V(0.038, 0.142, 0.125), 7, slot, H)
        m.ball(h(0, 0.39, 0.493), (0.087, 0.096, 0.029), 48, R=H)
        m.ball(h(0, 0.39, 0.513), (0.056, 0.064, 0.019), 59, R=H)
        for a in range(3):
            m.box(h(0, 0.39, 0.535), (0.084, 0.012, 0.008), 57, 0, H @ roll(a * pi / 3))
        m.shape(
            hip,
            [0.16, 0.386, 0.421, 0.419, 0.377, 0.03],
            [0.82, 0.848, 0.913, 1.04, 1.124, 1.14],
            6,
            _material(m, CharacterSpec("scarf", "scarf"), None)[1],
            B,
            35,
            0.93,
        )
        for j in range(2):
            a = np.linspace(0, 1, 16)[:, None]
            tail = np.hstack(
                (
                    0.29 + a * (0.57 + j * 0.21),
                    0.98 - a * (0.41 + j * 0.15) + 0.09 * np.sin(a * 7 - t * 9) * a,
                    -0.06 - 0.18 * a,
                )
            )
            q = np.stack((tail, tail + 0.16 * up), 1)
            m.add(q @ B.T + hip, 16, 12, uv=q, closed=False)
            fringe(m, q, B, hip, 32, 0)
    elif who == 7:
        m.shape(
            head,
            [0.01, 0.446, 0.475, 0.49, 0.514, 0.52, 0.486, 0.348, 0.01],
            [0.216, 0.216, 0.25, 0.69, 0.718, 0.895, 0.981, 1.037, 1.05],
            6,
            slot,
            H,
            49,
        )
        m.shape(head, [0.01, 0.477, 0.48, 0.01], [0.213, 0.213, 0.311, 0.311], 7, slot, H, 49)
    elif who in [5, 6, 8]:
        _hair(m, head, H, who, slot)
        if who in [5, 6]:
            for d in [-1, 1]:
                m.ball(body(0.103 * d, 0.857, 0.288), (0.126, 0.082, 0.067), 32, R=B @ roll(d * 0.174))
            m.ball(body(0, 0.857, 0.339), 0.071, 48)
            if who == 5:
                for j in range(3):
                    m.box(
                        body(0.102 + j * 0.036, 0.704 + 0.013 * (j % 2), 0.23),
                        (0.054, 0.095, 0.028),
                        57,
                        0,
                        B @ roll(0.47),
                    )
                m.box(body(0.142, 0.655, 0.24), (0.161, 0.035, 0.027), 35, 0, B)
                m.ball(body(-0.152, 0.316, 0.242), (0.084, 0.084, 0.032), 48, R=B)
                m.ball(body(-0.152, 0.316, 0.27), (0.066, 0.066, 0.013), 57, R=B)
                for x, y in [(0.019, 0.032), (-0.035, 0.007)]:
                    m.rod(body(-0.152, 0.316, 0.284), body(-0.152 + x, 0.316 + y, 0.284), 0.006, 35, 0, 6)
                for j in range(10):
                    u = j / 9
                    m.ball(
                        body(-0.15 + 0.18 * u, 0.387 + 0.121 * u - 0.07 * sin(u * pi), 0.238 + 0.045 * u),
                        0.014,
                        48,
                        n=8,
                        m=5,
                    )
        else:
            m.rod(body(-0.344, 0.93, 0.199), body(0.31, 0.06, 0.24), 0.068, 35)
    else:
        if who == 9:
            q = lathe(
                [0.01, 0.507, 0.525, 0.508, 0.42, 0.287, 0.01],
                [0.207, 0.207, 0.336, 0.469, 0.598, 0.698, 0.722],
                49,
            )
            q[:, :, 2] += 0.077 * np.sin(q[:, :, 1] * 5)
            q[:, :, 1] -= 0.169 * q[:, :, 2]
            m.add(q @ H.T + head, 6, slot, uv=q)
            m.shape(
                h(0, 0, 0.119),
                [0.01, 0.491, 0.498, 0.487, 0.01],
                [0.192, 0.192, 0.216, 0.242, 0.242],
                7,
                slot,
                H,
                49,
                1.22,
            )
        elif who == 10:
            m.shape(
                head,
                [0.01, 0.478, 0.478, 0.444, 0.355, 0.217, 0.01],
                [0.224, 0.224, 0.378, 0.478, 0.556, 0.589, 0.601],
                6,
                slot,
                H,
                53,
            )
            m.shape(
                head,
                [0.01, 0.531, 0.571, 0.579, 0.522, 0.01],
                [0.202, 0.202, 0.222, 0.255, 0.25, 0.25],
                7,
                slot,
                H,
                55,
            )
        else:
            m.shape(
                head,
                [0.01, 0.464, 0.463, 0.447, 0.412, 0.01],
                [0.286, 0.286, 0.36, 0.541, 0.603, 0.62],
                6,
                slot,
                H,
                45,
            )
            m.shape(
                head,
                [0.01, 0.642, 0.722, 0.721, 0.624, 0.01],
                [0.272, 0.272, 0.301, 0.327, 0.316, 0.316],
                7,
                slot,
                H,
                57,
            )
    for i, d in enumerate([-1, 1]):
        foot, anchor, *angle = (o + A @ V(0.194 * d, 0, 0.056 * d), 0) if feet is None else feet[i]
        footA = angle[0] if angle else A
        toe = foot + footA @ V(0.086 * d, 0, 0.205)
        ankle = foot + up * 0.041
        thigh = body(d * 0.144, 0.06, 0)
        knee = (thigh + ankle) * 0.5 + A @ V(
            0.033 * d, 0, 0.081 + max(0.0, L - np.linalg.norm(thigh - ankle)) * 0.59
        )
        m.leg(ankle, knee, thigh, d)
        if who == 4:
            m.ball((foot + toe) / 2 + up * 0.089, (0.123, 0.058, 0.21), 15, 4, footA @ rot(d * 0.31), 17, 11)
            m.ball(toe + up * 0.144, 0.073, 7, slot)
            m.ball(foot + footA @ V(0.028 * d, 0.145, 0.081), (0.113, 0.041, 0.087), 7, slot, footA)
        else:
            m.rod(ankle, toe + up * 0.041, 0.041, 8, d)
            m.ball(toe + up * 0.041, 0.041, 8, d, n=9, m=7)
        m.soles.append((foot, toe))
        if anchor is not None:
            m.contacts.append((id or spec.name, d, anchor, foot, toe))
        sh = body(min(0.39, w * 0.92) * d, 0.872, 0.034)
        hand = (
            hands[i]
            if hands is not None and hands[i] is not None
            else body(d * (w + 0.136), 0.036 + 0.05 * sin(5 * t + d), 0.094)
        )
        bend = V(0.108 * d, -0.18 if hand[1] > hip[1] + 0.3 else -0.02, -0.127)
        m.leg(sh, (sh + hand) / 2 + B @ bend, hand, d, 0.032)
        mitten(m, hand, sh, d, B)
    return head, H
