from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d


def V(*args):
    return np.array(args, dtype=float)


up = V(0, 1, 0)
eye3 = np.eye(3)


def rot(a):
    s, c = sin(a), cos(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def tilt(a):
    s, c = sin(a), cos(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def roll(a):
    s, c = sin(a), cos(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-10)


def sat(x):
    return min(1.0, max(0.0, x))


def ease(a, b, x):
    t = sat((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


@lru_cache(None)
def triangles(rows, cols):
    v = np.arange(rows * cols, dtype="i4").reshape(rows, cols)[:-1, :-1].ravel()
    return (v[:, None] + np.array([0, 1, cols, cols, 1, cols + 1], np.int32)).flatten()


@lru_cache(None)
def roundmesh(n, m):
    a = np.linspace(-pi / 2, pi / 2, m)
    return lathe(np.cos(a), np.sin(a), n)


def lathe(rad, y, n, angle=2 * pi):
    a = np.linspace(0, angle, n)
    r = np.asarray(rad)[:, None]
    return np.stack((r * np.sin(a), np.broadcast_to(np.array(y)[:, None], (len(r), n)), r * np.cos(a)), 2)


def normals(p, closed=True):
    h = np.empty_like(p)
    h[:, 1:-1] = p[:, 2:] - p[:, :-2]
    h[:, 0] = p[:, 1] - p[:, -2 if closed else 0]
    h[:, -1] = h[:, 0] if closed else p[:, -1] - p[:, -2]
    d = np.empty_like(p)
    d[1:-1] = p[2:] - p[:-2]
    d[0] = p[1] - p[0]
    d[-1] = p[-1] - p[-2]
    return unit(np.cross(h, d))


def align(y):
    y = unit(y)
    x = unit(np.cross(y, [0.0, 0.0, 1.0] if abs(y[2]) < 0.97 else [1.0, 0.0, 0.0]))
    return np.column_stack((x, y, np.cross(x, y)))


class Mesh:
    def __init__(self):
        self.v = []
        self.i = []
        self.count = 0
        self.soles = []
        self.contacts = []
        self.materials = []

    def add(self, p, k, c=0, n=None, uv=None, closed=True):
        if n is None:
            n = normals(p, closed)
        ar = np.empty((*p.shape[:2], 11), "f4")
        ar[:, :, :3] = p
        ar[:, :, 3:6] = n
        ar[:, :, 6:9] = p if uv is None else uv
        ar[:, :, 9] = k
        ar[:, :, 10] = c
        self.v.append(ar.reshape(-1, 11))
        self.i.append(triangles(*p.shape[:2]) + self.count)
        self.count += p.shape[0] * p.shape[1]
        if k in [4, 5, 6, 7, 15]:
            width = (
                0.037 - 0.016 * n[:, :, 1:2] + 0.012 * n[:, :, 0:1]
                if k == 4
                else 0.023
                if k in (6, 7)
                else 0.031
            )
            shell = p + width * n

            self.add(shell, 3, n=n)

    def pack(self):
        if not self.count:
            return None
        return np.concatenate(self.v), np.concatenate(self.i)

    def ball(self, pos, size, k, c=0, R=eye3, n=15, m=10):
        q = roundmesh(n, m)
        self.add((q * size) @ R.T + pos, k, c, unit(q / size) @ R.T, q)

    def rod(self, a, b, r, k, c=0, n=12):
        direction = np.asarray(b) - a
        p = lathe([r, r], [0, np.linalg.norm(direction)], n)
        self.add(p @ align(direction).T + a, k, c)

    def leg(self, a, joint, b, side, r=0.029):
        t = np.linspace(0, 1, 17)[:, None]
        bend = joint - (a + b) * 0.5
        path = a + t * (b - a) + 4 * t * (1 - t) * bend
        axis = unit(b - a + 4 * (1 - 2 * t) * bend)
        x = unit(np.cross(axis, [0.0, 0.0, 1.0]))
        z = np.cross(x, axis)
        ang = np.linspace(0, 2 * pi, 15)[None, :, None]
        n = x[:, None, :] * np.sin(ang) + z[:, None, :] * np.cos(ang)
        self.add(path[:, None, :] + r * n, 8, side, n=n)

    def box(self, p, size, k, c=0, R=eye3):
        q = cube * size
        n = cuben @ R.T
        a = np.empty((24, 11), "f4")
        a[:, :3] = q @ R.T + p
        a[:, 3:6] = n
        a[:, 6:9] = cube if k in (37, 50, 51) else q
        a[:, 9] = k
        a[:, 10] = c
        self.v.append(a)
        self.i.append(cubei + self.count)
        self.count += 24

    def shape(self, p, r, h, k, c=0, R=eye3, n=37, depth=1):
        q = lathe(r, h, n)
        q[:, :, 2] *= depth
        self.add(q @ R.T + p, k, c, uv=q)


cube = np.array([[-1, -1, 1], [1, -1, 1], [-1, 1, 1], [1, 1, 1]], float) / 2
faces = [rot(i * pi / 2) for i in range(4)] + [tilt(pi / 2), tilt(-pi / 2)]
cube = np.vstack([cube @ M.T for M in faces])
cuben = np.repeat(np.array([M[:, 2] for M in faces]), 4, axis=0)
cubei = np.concatenate([triangles(2, 2) + i * 4 for i in range(6)])


def smooth(table, sd):
    a = np.array(table)
    t = np.arange(a[0, 0] - 1, a[-1, 0] + 1.2, 0.002)
    y = PchipInterpolator(a[:, 0], a[:, 1:])(np.clip(t, a[0, 0], a[-1, 0]))
    return CubicSpline(t, gaussian_filter1d(y, sd / 0.002, axis=0))
