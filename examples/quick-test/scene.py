"""A little snow on top."""

from math import sin
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.animation import walk, gesture, turn
from engine.characters.presets import dew
from engine.core import V
from engine.environments import terrain, pine, bank


def world(m):
    terrain(
        m,
        np.linspace(-70, 70, 100),
        np.linspace(-65, 45, 95),
        lambda x, z: np.maximum(-z - 3, 0) * (0.15 + 0.07 * np.sin(x * 0.48 + z * 0.2)),
    )
    rng = np.random.default_rng(7)
    for i in range(70):
        x, z = rng.uniform(-24, 20), rng.uniform(-21, -5)
        pine(m, V(x, -0.1, z), rng.uniform(4, 13), i)
    for i, (x, z, h) in enumerate([(-6, -1, 6), (-3, -4, 4), (1, -3, 6), (5, -1, 7), (8, 1, 6), (-6, 4, 4)]):
        pine(m, V(x, 0, z), h, i)
        bank(m, V(x, 0.05, z), (1.6, 0.64, 1.3))


wide = Shot(
    "clearing",
    0,
    [
        (-0.5, (-1.6, 2.4, 6.9), (-4.2, 1.8, -0.3), 46),
        (1.6, (1.6, 2.15, 6.75), (-1.05, 1.8, 1.3), 46),
        (3.6, (4.65, 1.55, 6.95), (2.12, 1.81, 2.85), 44),
    ],
    light="dawn",
    shadow=((0, 0, 0), 17),
    sd=0.33,
)

close = Shot(
    "snowcap",
    3.4,
    [
        (3.4, (3.76, 2.21, 6.18), (1.86, 2.92, 2.68), 42),
        (4.4, (4.28, 2.68, 6.1), (2.56, 2.96, 3.02), 45),
        (6.0, (4.19, 2.79, 5.85), (2.6, 2.81, 3.02), 51),
    ],
    light="dawn",
    shadow=((0, 0, 0), 17),
    sd=0.3,
)


def make(hero):
    def animate(m, t):
        # Brake smoothly on a planted step, then look up at the rumble.
        dt = min(1.0, max(0.0, t - 3.25))
        clock = min(t, 3.25) + dt - 0.5 * dt**2
        look = gesture(t, 2.44, 5.13)
        hit = gesture(t, 4.24, 4.69)
        face = "blink" if 0.73 < t < 0.87 or 4.26 < t < 4.64 else "surprised" if 2.62 < t < 5.24 else "smile"
        h, H = walk(
            m,
            clock,
            hero,
            V(-3.55, 0, 0),
            1.1,
            stride=0.81,
            cadence=2.2,
            turn=turn(t, 1.4, 2.77, -0.17, -0.55),
            nod=0.05 * sin(6 * t) - 0.34 * look + 0.39 * hit,
            wave=gesture(t, 4.78, 6.45),
            expression=face,
        )
        cap = h + H @ V(0, 0.46, 0)
        if 3.4 <= t < 4.28:
            m.ball(V(2.42, 3.69 + 5.3 * (4.28 - t) * (t - 2.95), 3.06), 0.38, 24)
        elif t >= 4.28:
            m.ball(cap, (0.48, 0.27, 0.46), 24)
            for d in (-1, 1):
                m.ball(cap + H @ V(0.29 * d, -0.06, 0.08), (0.21, 0.17, 0.27), 24)
            m.air.powder(cap, (t - 4.28) * 1.6, 1.28)
        m.air.snow(m.eye, t)
        m.air.breath(h, H, t)

    return Scene(
        length=6,
        shots=[wide, close],
        world=world,
        cast=(hero,),
        animate=animate,
        cues=[(j / 2.2, "step") for j in range(9)]
        + [(0.54, "thump"), (2.42, "rumble"), (4.28, "thump"), (5.24, "chime")],
    )


scene = make(dew)
