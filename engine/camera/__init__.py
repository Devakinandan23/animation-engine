from dataclasses import dataclass, field

import numpy as np
from scipy.spatial.transform import Rotation

from ..core import roll, smooth, unit, up
from ..lighting import SUNS


@dataclass
class Shot:
    name: str
    start: float
    keys: list
    light: str = "noon"
    shadow: tuple = ((0, 0, 0), 24)
    sd: float = 0.145
    fast: tuple = ()
    rush: tuple = ()
    rim: float = 1.0
    spline: object = field(init=False, repr=False)

    def __post_init__(self):
        if self.light not in SUNS or self.shadow[1] <= 0 or self.sd <= 0:
            raise ValueError(f"{self.name}: invalid light, shadow size or smoothing")
        rows = []
        for t, p, q, f, *b in self.keys:
            d = np.asarray(q) - p
            if np.linalg.norm(d[[0, 2]]) < 1e-8 or not 0 < f < 180:
                raise ValueError("Aim away from the vertical camera axis and use 0 < FOV < 180")
            rows.append([t, *p, *unit(d), np.linalg.norm(d), f, b[0] if b else 0])
        self.spline = smooth(rows, self.sd)


def project(a):
    eye = a[:3]
    direction = unit(a[3:6])
    focus, fov, bank = a[6:9]
    right = unit(np.cross(direction, up))
    basis = np.column_stack((right, np.cross(right, direction), -direction)) @ roll(np.deg2rad(bank))
    view = np.eye(4)
    view[:3, :3] = basis.T
    view[:3, 3] = -basis.T @ eye
    lens = np.tan(np.deg2rad(fov / 2))
    near, far = 0.06, 900
    proj = np.array(
        [
            [16 / 9 / lens, 0, 0, 0],
            [0, 1 / lens, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    return eye, basis, lens, proj @ view, focus


def metrics(shot, t):
    spline = shot.spline
    data = spline(t)
    vel, acc, jerk = (np.linalg.norm(spline(t, i)[:, :3], axis=1) for i in [1, 2, 3])
    rotation = Rotation.from_matrix(np.stack([project(a)[1] for a in data]))
    steps = np.rad2deg((rotation[1:] * rotation[:-1].inv()).magnitude()) if len(t) > 1 else np.zeros(1)

    def isolated(x):
        return max(0.0, np.max(x[1:-1] - np.maximum(x[2:], x[:-2]))) if len(x) > 2 else 0.0

    return dict(
        distance_H=np.linalg.norm(np.diff(data[:, :3], axis=0), axis=1).sum(),
        speed=max(vel),
        acceleration=max(acc),
        jerk=max(jerk),
        rotation_step_degrees=max(steps),
        isolated_rotation_deg=isolated(steps),
        isolated_jerk_pct=100 * isolated(jerk) / max(1e-8, max(jerk)),
    )
