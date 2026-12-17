from collections.abc import Callable
from dataclasses import dataclass

from .camera import Shot
from .characters import CharacterSpec
from .core import Mesh
from .effects import Air


@dataclass
class Scene:
    length: float
    shots: list[Shot]
    world: Callable
    animate: Callable
    cast: tuple[CharacterSpec, ...] = ()
    cues: tuple = ()
    fps: int = 30
    audio_start: float = 0
    music: float = 1.0
    signs: tuple = ()
    shader: str = ""

    def __post_init__(self):
        if self.fps != 30 or self.audio_start < 0:
            raise ValueError("Use 30 fps and a nonnegative audio_start")
        starts = [round(x.start * self.fps) for x in self.shots] + [round(self.length * self.fps)]
        if not self.shots or starts[0] != 0 or any(a >= b for a, b in zip(starts, starts[1:])):
            raise ValueError("Shots must start on frame zero and have increasing start frames below length")
        if len(set(x.name for x in self.shots)) != len(self.shots) or len(
            set(x.name for x in self.cast)
        ) != len(self.cast):
            raise ValueError("Give each shot and cast member a unique name")

    def frames(self, name=None):
        end = round(self.length * self.fps)
        if name is None:
            return range(end)
        for i, x in enumerate(self.shots):
            if x.name == name:
                return range(
                    round(x.start * self.fps),
                    round(self.shots[i + 1].start * self.fps) if i + 1 < len(self.shots) else end,
                )
        raise ValueError(f"Unknown shot {name!r}")

    def shot(self, f):
        return next(x for x in reversed(self.shots) if round(x.start * self.fps) <= f)

    def geometry(self, t, eye, shot):
        m = Mesh()
        m.eye = eye
        m.shot = shot.name
        m.air = Air()
        m.uniforms = dict(tm=t, normalBlend=0.61, glint=-10.0, flash=0.0, burst=(0.0, 0.0, 0.0))
        self.animate(m, t)
        return m
