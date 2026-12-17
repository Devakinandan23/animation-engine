"""A wave on the way home."""

from math import sin

import numpy as np

from engine.animation import gesture, turn, walk
from engine.camera import Shot
from engine.characters.presets import dew, pip, ren
from engine.core import V
from engine.environments import bank, pine, terrain
from engine.scene import Scene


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


shot = Shot(
    "clearing",
    0,
    [
        (0, (-0.7, 2.4, 6.8), (-3, 1.8, 0), 52),
        (2.3, (2.75, 1.94, 5.55), (0.12, 1.92, 1.8), 56, -2),
        (4.6, (5.98, 2.45, 6.53), (3.36, 2.37, 3.54), 49, 1),
    ],
    light="dawn",
    shadow=((0, 0, 0), 17),
    sd=0.29,
)


def make(hero):
    def animate(m, t):
        h, H = walk(
            m,
            t,
            hero,
            V(-3.55, 0, 0),
            1.1,
            stride=0.81,
            cadence=2.2,
            turn=turn(t, 1.46, 2.71, -0.18, -0.56),
            nod=0.056 * sin(6 * t),
            wave=gesture(t, 2.8, 4.52),
            expression="blink" if 1.36 < t < 1.46 else "smile",
        )
        m.air.snow(m.eye, t)
        m.air.breath(h, H, t)

    return Scene(
        length=4.5,
        fps=30,
        shots=[shot],
        world=world,
        cast=(hero,),
        animate=animate,
        cues=[(j / 2.2, "step") for j in range(10)] + [(3.52, "chime")],
    )


scene = {hero.name.lower(): make(hero) for hero in (dew, pip, ren)}
