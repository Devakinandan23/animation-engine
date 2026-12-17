"""The turn and the freeze. Shot times are local to the 34.6 s narration cut."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline

from engine.camera import Shot
from engine.characters import fringe, mitten, outfit
from engine.characters.presets import fur, guest
from engine.characters.presets import skier as rider
from engine.core import (
    V,
    align,
    ease,
    eye3,
    lerp,
    normals,
    roll,
    rot,
    smooth,
    tilt,
    unit,
    up,
)
from engine.effects import chunks, slab
from engine.environments import bell, bridge, frost, house, lantern, pine, tower
from engine.scene import Scene

s = 0.36


def height(z):
    z = np.asarray(z)
    return -s * (np.clip(z, -4, 61) + np.clip(z + 4, -8, 0) ** 2 / 16 - np.clip(z - 52, 0, 9) ** 2 / 18)


base = float(height(61))
chim = V(9.6, base + 16.35, 74.0)


def world(x, h, z):
    return V(x, height(z) + h, z)


def course():
    t = np.arange(-0.5, 10, 0.001)
    speed = smooth(
        [
            (0, 0),
            (1.72, 0),
            (1.98, 2),
            (2.8, 11),
            (3.43, 12.5),
            (3.94, 1.35),
            (4.48, 1.2),
            (5.25, 18),
            (6, 25),
            (9, 25),
        ],
        0.065,
    )(t).ravel()
    speed[t <= 1.72] = 0
    yaw = np.array([-0.62 + 1.48 * ease(2.69, 3.8, v) - 0.59 * ease(4.39, 5.48, v) for v in t])
    vel = speed[:, None] * np.column_stack((np.sin(yaw), np.cos(yaw)))
    x, z = cumulative_trapezoid(vel, t, initial=0, axis=0).T
    return CubicSpline(t, np.column_stack((x, height(z), z, yaw, speed)))


path = course()


def run(t):
    x, y, z, yaw, speed = path(t)
    Z = unit(V(sin(yaw), -s * cos(yaw), cos(yaw)))
    Y = unit(V(0, 1, s))
    return V(x, y, z), np.column_stack((np.cross(Y, Z), Y, Z))


# Shoe sole marks, in ski coordinates. Shoe geometry is measured separately.
def skis(t):
    root, R = run(t)
    for d in (-1, 1):
        yield d, root + R @ V(0.207 * d, 0, 0.068 * d), R


front_path = smooth(
    [
        (0, 11),
        (4.55, 11),
        (4.8, 12.3),
        (5.15, 17),
        (5.5, 26.8),
        (6, 40),
        (6.65, 56),
        (7.2, 78.4),
        (7.9, 110),
        (9, 139),
    ],
    0.085,
)


def front(t):
    return float(front_path(t)[0])


def flight():
    keys = []

    def look(t, p, q, fov, bank=0):
        keys.append((t, p, q, fov, bank))

    def ski(t, x, y, z, h, fov, bank=0, a=0, b=0):
        root = path(t)[:3]
        look(t, root + V(x, y, z), root + V(a, h, b), fov, bank)

    ski(-0.5, 3, 14, -18, -8, 64, 0, -1, 22)
    ski(0, -3, 14, -16, -7, 65, 0, 2, 23)
    ski(0.27, -8, 7.6, -5, 0.05, 69, -4, 0.64, 3)
    ski(0.59, -7.2, 4.5, 2.7, 1.75, 66, -6, 0.43)
    ski(0.85, -4.24, 1.52, 4.63, 2.36, 67, -2)
    ski(1.08, -2.14, 0.91, 4.28, 2.23, 64, 1)
    ski(1.42, -0.75, 1.59, 3.32, 2.31, 55, 0)
    ski(1.65, 0.28, 2.02, 3.18, 1.97, 54, -2)
    ski(1.93, 1.55, 1.18, 3.09, 1.35, 60, -4)
    ski(2.15, 2, 0.56, 2.5, 0.51, 63, -7, -0.26, 0.39)
    ski(2.43, 1.24, 0.34, 1.93, -0.10, 61, -9, -0.6, 0.89)
    ski(2.67, 0.85, 0.39, 1.85, -0.16, 60, -9, -0.69, 0.99)
    ski(2.92, 1.15, 0.85, 2.41, 0.03, 63, -6, -0.5, 0.91)
    ski(3.13, 1.65, 2.1, 3.98, 0.83, 66, 2, 0.61, 0.62)
    ski(3.4, 1.43, 4.01, 5.43, 1.09, 64, 7, 1.0, 0.3)
    ski(3.68, 0.2, 6.12, 6.44, 1.12, 60, 8, 0.35, -0.65)
    ski(4, -0.96, 7.77, 6.87, 1.36, 62, 4, -0.65, -2.42)
    ski(4.44, -1.34, 8.34, 7.4, 1.53, 64, 0, -0.75, -2.45)
    ski(4.79, -0.56, 6.74, 8.34, 1.71, 65, -3, -0.48, -1.43)
    ski(5.15, 0.08, 3.64, 9.23, 2, 63, -4, -0.13, -0.65)
    ski(5.43, -1.5, 1.65, 10.36, 2.25, 65, -2, -0.48, -0.35)
    look(5.66, world(-3.54, 4.16, 42.2), world(5.82, 2.4, 34), 69, 5)
    look(5.88, world(-8.66, 4.84, 50.7), world(5.6, 6.53, 52), 76, 7)
    look(6.11, V(-7.74, base + 8.2, 58.1), V(6, base + 8.8, 66.1), 75, 4)
    look(6.36, V(-0.76, base + 7.9, 64.12), V(5.4, base + 8.48, 66.5), 67, 1)
    look(6.57, V(1.99, base + 8.3, 66.44), V(5.35, base + 8.32, 66.5), 61, -3)
    look(6.73, V(1.36, base + 8.91, 68.27), V(5.37, base + 8.38, 66.5), 63, -5)
    look(6.95, V(-0.18, base + 12.97, 72.88), V(6.54, base + 12.47, 69.12), 67, -7)
    look(7.21, V(0.61, base + 18.47, 77.7), chim - up * 0.04, 62, -4)
    look(7.47, V(4.47, base + 18.28, 79.18), chim, 54, 0)
    look(7.93, V(6.39, base + 17.75, 79.98), chim, 50, 1)
    look(8.42, V(7.33, base + 17.18, 79.97), chim, 48, 0)
    look(9.2, V(8.25, base + 17.04, 79.84), chim, 47, 0)
    return keys


freeze = Shot(
    "freeze",
    8.7,
    [
        (t - 34.6, *k)
        for t, *k in [
            (43.22, [-3, 3.5, 5], [0, 1.6, 0], 54, 4),
            (43.74, [-1, 2.52, 3], [0, 2.18, 0], 49, -6),
            (44.42, [-0.57, 2.52, 2.74], [0, 2.16, 0], 48, -5),
            (44.95, [1.58, 1.78, 5.3], [0, 0.44, 0], 57, -2),
        ]
    ],
    sd=0.121,
    light="alpine",
    shadow=((0, 0, 0), 32),
)

square = V(-12, base, 88)
bakery = V(-94, base, 73)


def landscape(m):
    rng = np.random.default_rng(42)
    r = rng.uniform
    # Rings of broken Alpine ridges with alternating ledges.
    for j in range(43):
        a = j * 2.399
        dist = r(224, 315) + 58 * max(0, cos(a))
        R = rot(a)
        o = V(-41, -43, 32) + R[:, 2] * dist
        ang = np.linspace(0, 2 * pi, 89)
        u = np.linspace(0, 1, 39)[:, None]
        h = dist * r(0.30, 0.64)
        h *= 1 - 0.32 * abs(cos(a))
        radius = r(46, 102)
        folds = 1 + 0.098 * np.cos(7 * ang) + 0.071 * np.cos(12 * ang + 1) + 0.075 * np.sin(19 * ang)
        dr = radius * ((1 - u) ** 1.11 * folds + u * (1 - u) * np.sin(5 * ang + u * 6) * 0.23)
        dr *= 1 + r(-0.054, 0.054, dr.shape)
        dr[:, -1] = dr[:, 0]
        q = np.stack((dr * np.sin(ang) + u * h * 0.19, u * h + 0 * dr, dr * np.cos(ang)), 2)
        m.add(q @ R.T + o, 21, r(0.3, 0.7), uv=q)

    def grid(x, z):
        x, z = np.meshgrid(x, z)
        gap = abs(x + 41)
        dx = np.where(x < -41, x + 83, x)
        side = np.clip((abs(dx) - 9) / 16, 0, 1) ** 2 * np.clip((59 - z) / 17, 0, 1)
        y = height(z) + side * (2.5 + 2 * np.sin(dx * 0.33 + z * 0.13) + 3 * np.sin(z * 0.28 + x * 0.12) ** 2)
        y += np.clip(-z - 4, 0, 120) * 0.55
        rise = np.clip((-z - 7) / 74, 0, 1)
        y += rise * (
            3.61 * np.cos(dx * 0.52 + 0.044 * z)
            + 1.2 * np.sin(dx * 0.976 - 0.11 * z)
            + 36 * np.exp(-(((dx + 3 + 0.12 * (z + 74)) / 24) ** 2) - ((z + 89) / 29) ** 2)
            + 4 * np.cos(0.21 * dx + 0.15 * z)
            + 4 * np.sin(0.39 * dx + 0.09 * z)
            + 1.4 * np.sin(0.76 * dx - 0.2 * z)
        )
        y += np.minimum(z + 91, 0) * 1.62
        y -= (
            np.clip((19 - gap + np.sin(0.12 * z) * 1.16 + 0.56 * np.sin(0.51 * z)) / 10, 0, 1) ** 0.63
            * 61
            * np.clip((z - 3) / 47, 0, 1)
        )
        return np.stack((x, y, z), 2)

    x = np.r_[
        np.linspace(-231, -112, 48, endpoint=False),
        np.linspace(-112, -28, 221, endpoint=False),
        np.linspace(-28, 28, 301),
        np.linspace(29, 170, 84),
    ]
    z = np.r_[np.linspace(-204, -4, 150, endpoint=False), np.linspace(-4, 96, 431), np.linspace(97, 271, 125)]
    q = grid(x, z)
    m.add(q, 20, n=-normals(q, False))
    m.box(V(-41, base - 54, 153), V(36, 1, 242), 49)

    def tree(o, h):
        pine(m, o, h, r(0, 6))

    for i in range(264):
        x = r(10, 55) * (-1 if i % 2 else 1)
        z = r(-20, 101)
        if z > 49 and -32 < x < 36 or x < -20:
            continue
        if 43 < z < 60 and -13 < x < 0:
            continue
        if z < 8 and x < 0 and x > -19:
            continue
        if -13 < z < 4 and 0 < x < 27:
            continue
        y = grid([x], [z])[0, 0, 1]
        if i % 5 == 1 or i % 11 == 0:
            sz = V(r(1.37, 3.8), r(0.96, 3.4), r(1.2, 3))
            o = V(x, y - 0.27, z)
            m.ball(o, sz, 25, 0, rot(x), 10, 6)
            m.ball(o + up * sz[1] * 0.45, sz * V(0.94, 0.74, 0.96), 24, 0, rot(x), 13, 8)
        else:
            tree(V(x, y, z), r(3.1, 10.4))
    for x, z, h in [
        (-10, -5.7, 3),
        (-7, -8, 2.4),
        (6, 1.85, 3.1),
        (8, -7.3, 5.1),
        (6.25, 4, 2.73),
        (5.7, 7.4, 4.7),
        (-8.8, 11, 5),
        (-8, 18, 3.8),
        (9, 17, 5.3),
        (-5, 25, 7),
        (8, 25, 6.5),
        (6.9, 32, 8),
        (-3.9, 32, 6.4),
        (-4.3, 37, 5.3),
        (4.14, 40, 8.5),
        (-9.7, 44, 9),
        (1.54, 47, 7.05),
        (-12, 52, 6.3),
        (-12, 63, 8),
    ]:
        tree(world(x, -0.1, z), h)
    for i in range(1020):
        x, z = r(-140, 60), r(-47, 164)
        if abs(x + 41) < 21 or -18 < x < 36 and z < 125:
            continue
        if abs(x + 86) < 6 and z < 74 or -102 < x < -62 and 64 < z < 125:
            continue
        if -22 < x < 42 and 70 < z < 125:
            continue
        y = grid([x], [z])[0, 0, 1]
        h = r(2.1, 7.88)
        if i % 7 == 0 and z < 70:
            tree(V(x, y, z), h)
        else:
            for j in range(3):
                w = (0.27 - 0.052 * j) * h
                m.shape(
                    V(x, y + j * h * 0.24, z),
                    [0.02, w, w * 0.96, w * 0.57, 0.012],
                    np.array([0.03, 0.12, 0.19, 0.33, 0.57]) * h,
                    23,
                    n=8,
                )
                m.shape(
                    V(x, y + j * h * 0.24, z),
                    [w * 0.96, w * 0.77, w * 0.51, 0.01],
                    np.array([0.18, 0.27, 0.39, 0.61]) * h,
                    24,
                    n=8,
                )
    for x, z, h in [
        (-91, 23, 8),
        (-82, 18, 8),
        (-92, 45, 7),
        (-82, 46, 9),
        (-83, 61, 6),
        (-92, 60, 6),
        (-95, 79, 6),
        (-76, 86, 10),
        (-20, 87, 9),
        (-18, 98, 7),
        (16, 105, 6),
        (30, 115, 8),
    ]:
        tree(world(x, 0, z), h)


def hotel(m):
    def box(x, h, z, w, y, d, k, c=0):
        m.box(V(x, base + h, z), V(w, y, d), k, c)

    box(13, 5.4, 67, 13, 14.4, 26, 30)
    for h in (1.72, 6.06, 10.47, 12.37):
        box(13, h, 67, 13.43, 0.235, 26.35, 31)
        box(13, h - 0.17, 67, 13.32, 0.132, 26.22, 32)
    for z in np.arange(56.5, 80, 4):
        box(6.43, 6, z, 0.36, 12, 0.357, 31)
        for y in np.arange(0.3, 12, 0.56):
            box(6.36, y, z, 0.33, 0.49, 0.5, 31)
    for j, z in enumerate(np.arange(54.5, 79, 4)):
        for y in (1.83, 6.18):
            box(6.39, y + 1.81, z, 0.38, 3.76, 2.31, 31)
            box(6.175, y + 1.78, z, 0.09, 3.48, 2.03, 34, j)
            for d in (-1, 1):
                box(6.13, y + 1.8, z + d * 1.38, 0.22, 3.44, 0.52, 32)
                for k in range(9):
                    box(6.02, y + 0.27 + k * 0.369, z + d * 1.38, 0.053, 0.17, 0.485, 35)
                box(6.05, y + 1.76, z + d * 0.49, 0.14, 3.49, 0.044, 31)
            box(6.02, y + 1.76, z, 0.15, 3.49, 0.094, 31)
            for h in [1.32, 2.67]:
                box(6.02, y + h, z, 0.15, 0.076, 2.1, 31)
            box(6.07, y + 3.58, z, 0.69, 0.19, 2.66, 31)
            box(5.5, y, z, 2.43, 0.218, 3.86, 31)
            box(5.5, y - 0.133, z, 2.23, 0.12, 3.68, 32)
            for j2 in range(17):
                zz = z - 1.8 + j2 * 0.225
                box(4.41, y + 0.676, zz, 0.049, 1.17, 0.049, 35)
                m.ball(V(4.41, base + y + 0.8, zz), V(0.059, 0.114, 0.059), 35, n=7, m=6)
            for d in (-1, 1):
                for i in range(9):
                    box(4.42 + i * 0.224, y + 0.676, z + d * 1.8, 0.048, 1.17, 0.048, 35)
                box(5.33, y + 1.27, z + d * 1.8, 2, 0.096, 0.116, 35)
                m.ball(V(4.41, base + y + 1.399, z + d * 1.8), 0.142, 11, 1)
            box(4.41, y + 1.252, z, 0.147, 0.117, 3.84, 35)
            box(4.41, y + 1.322, z, 0.16, 0.038, 3.84, 11, 1)
            for i in range(5):
                m.ball(
                    V(4.41, base + y + 1.35, z + (0.755 * i - 1.51)),
                    (0.123, 0.067 + 0.033 * sin(i + z), 0.519),
                    24,
                    n=10,
                    m=6,
                )
            m.ball(V(6.02, base + y + 3.696, z), (0.424, 0.128, 1.35), 24, n=14, m=7)
            for i in (-1, 1):
                frost(m, V(5.77, base + y + 3.599, z + i * 1.17), 0.28 + 0.17 * sin(z + i))
    for y in (1.87, 6.22):
        for x in (8, 11, 14, 17):
            box(x, y + 1.66, 80.14, 2.27, 3.52, 0.31, 31)
            box(x, y + 1.66, 80.35, 1.91, 3.23, 0.21, 34)
            box(x, y + 1.66, 80.48, 0.117, 3.24, 0.12, 31)
            box(x, y + 1.91, 80.48, 1.91, 0.094, 0.12, 31)
            box(x, y + 0.02, 80.63, 2.7, 0.18, 0.81, 24)
    # A striped awning and gilded lettering over the coffee gallery.
    for i in range(78):
        z = 54 + i / 3
        m.box(V(5.48, base + 10.51, z), V(2.42, 0.09, 0.338), 36, i % 2, roll(0.24))
        m.ball(V(4.31, base + 10.22, z), V(0.114, 0.175, 0.146), 72, i % 2, n=10, m=7)
    for h, w, d, k in [(12.55, 14.3, 27, 32), (12.79, 14.75, 27.26, 35), (13.06, 15, 27.65, 24)]:
        box(13, h, 67, w, 0.34, d, k)
    for i in range(81):
        frost(m, V(5.62, base + 13.04, 53.42 + 0.337 * i), 0.28 + 0.51 * sin(i * 1.18) ** 4)
    for z in (55.9, 77.96):
        o = V(9, base + 12.69, z)
        m.shape(o, [3.19, 3.08, 2.97, 2.75, 1.93, 0.11], [0, 0.14, 0.27, 0.51, 1.36, 1.75], 35, n=9)
        m.shape(o, [3.11, 3.15, 2.91, 2.18, 0.01], [0.29, 0.38, 0.63, 1.39, 1.89], 24, n=9)
    box(6.13, 11.56, 66.5, 0.29, 1.38, 14.41, 11, 1)
    box(5.93, 11.56, 66.5, 0.21, 1.21, 14.23, 37)
    for y in (2, 6.3):
        for x in (8, 11, 14, 17):
            box(x, y + 1.66, 53.9, 2, 3.31, 0.42, 31)
            box(x, y + 1.66, 53.63, 1.74, 2.94, 0.18, 34)
            box(x, y + 1.66, 53.52, 0.083, 2.94, 0.09, 31)

    # Masonry stack, stepped cornice, hollow pot with a little icing of snow.
    def cap(h, w, y, k):
        box(9.6, h, 74, w, y, w, k)

    cap(14.98, 1.36, 4.35, 38)
    cap(16.74, 1.49, 0.117, 32)
    cap(16.87, 1.57, 0.14, 38)
    cap(17.02, 1.73, 0.19, 35)
    cap(17.145, 1.76, 0.116, 24)
    pot = V(9.6, base + 17.15, 74)
    m.shape(
        pot,
        [0.48, 0.438, 0.36, 0.359, 0.414, 0.42, 0.396, 0.292, 0.28, 0.272, 0.01],
        [0, 0.16, 0.21, 0.56, 0.58, 0.699, 0.73, 0.73, 0.65, 0.25, 0.24],
        39,
        n=17,
    )
    m.ball(pot + 0.5 * up, V(0.281, 0.017, 0.281), 35, n=21)
    for i in range(22):
        a = i * 2.4
        m.ball(
            pot + V(0.76 * sin(a), 0.037, 0.76 * cos(a)),
            V(0.31, 0.091 + 0.058 * cos(i), 0.267),
            24,
            n=12,
            m=7,
        )
    for z, d in [(73.51, 0.19), (74.45, 0.32), (74.27, 0.14)]:
        m.shape(V(8.81, base + 17.15, z), [0.012, 0.059, 0.084], [-d, -0.06, 0.02], 24, n=9)


pots = []


def world_mesh(m):
    landscape(m)
    hotel(m)
    pots.clear()
    rng = np.random.default_rng(117)
    for x0 in (-82, 0):
        for i in range(5):
            for j in range(5):
                x = x0 + (i - 2) * 11.8 + rng.uniform(-1, 1)
                z = 66 + j * 13 + rng.uniform(-1, 1)
                if abs(x + 41) < 23:
                    continue
                if x0 == -82:
                    if -100 < x < -81 and z < 81 or -102 < x < -71 and 85 < z < 110:
                        continue
                elif x > -5 and z < 87 or -18 < x < 0 and 77 < z < 104 or x > 17 and z >= 88:
                    continue
                if 86 < z < 100 and -80 < x < -3:
                    continue
                size = rng.uniform(6.7, 9.3), rng.uniform(5.47, 8.6), rng.random()
                pots.append(house(m, V(x, base, z), *size))

    pots.append(house(m, bakery + V(0, 0, -3.44), 8, 7.9, 0.45, True))
    for x, z in [(-104, 82), (-74, 84), (-17, 106), (2, 89), (19, 96)]:
        for i in range(9):
            c = V(x, base + 0.56, z + i * 1.186)
            m.box(c, [0.197, 1.22, 0.19], 44)
            m.ball(c + up * 0.652, [0.187, 0.111, 0.16], 24, n=9, m=5)
        for y in (0.481, 0.911):
            m.box(V(x, base + y, z + 4.74), (0.104, 0.123, 9.71), 44)

    tower(m, V(-82, base + 12, 94))
    o = square

    def box(x, y, z, a, b, c, k, v=0, R=eye3):
        m.box(o + V(x, y, z), V(a, b, c), k, v, R)

    box(0.6, 3, -2.54, 10.32, 7.3, 2.04, 30)
    for x in (-4.2, -2.5, 1.13, 3.84, 5.51):
        box(x, 3.31, -1.44, 0.34, 6.62, 0.38, 31)
        for y in (0.2, 4.12, 6.59):
            box(x, y, -1.39, 0.57, 0.33, 0.5, 31)
    for x in (-3.38, -1.1, 4.72):
        box(x, 2.42, -1.45, 1.15, 3.89, 0.23, 34)
    for y in [4.06, 6.69]:
        box(0.6, y, -1.47, 10.52, 0.23, 1.82, 32)
        box(0.6, y + 0.15, -1.47, 10.77, 0.165, 1.86, 24)
    box(2.5, 1.88, -1.29, 2.34, 3.82, 0.21, 35)
    box(-1.03, 3.86, -0.33, 3.22, 0.91, 0.16, 48)
    box(-1.03, 3.86, -0.21, 3.11, 0.82, 0.16, 50)
    for x in (-3.82, 1.16, 4.76):
        lantern(m, o + V(x, 3.034, -0.99))
        box(x, 3.46, -1.23, 0.071, 0.071, 0.69, 35)
    for i in range(34):
        x = -4.5 + i * 0.307
        if x < -2.72 or x > 0.69:
            frost(m, o + V(x, 4.2, -0.614), 0.281 + 0.297 * cos(3.71 * i) ** 4)
    for x in [-0.84, 0.89]:
        bell(m, o + V(x, 4.82, -0.66), True)
    bridge(m, V(-41, base + 0.24, 94))
    # Cable car above the left forest.
    a = V(-106, base + 12, 82)
    b = V(-93, 44, -49)
    for c in (a, b):
        m.rod(c - up * 17, c, 0.19, 35)
    m.rod(a, b, 0.055, 35)


def bindings(m, origin, R, d, planted):
    # The toe curl and flared swallow at the front are above the running surface.
    p = np.array(
        [
            [-0.88, 0, 0.052],
            [-0.81, 0, 0.076],
            [-0.34, 0, 0.065],
            [0.05, 0, 0.064],
            [0.68, 0, 0.073],
            [1.01, 0, 0.085],
            [1.14, 0.015, 0.089],
            [1.23, 0.053, 0.085],
            [1.32, 0.132, 0.071],
            [1.36, 0.196, 0.05],
            [1.38, 0.228, 0.002],
        ]
    )
    section = np.array([[-1, 0], [-1, 0.044], [-0.8, 0.052], [0.8, 0.052], [1, 0.044], [1, 0], [-1, 0]])
    q = np.zeros((len(p), len(section), 3))
    q[:, :, 0] = p[:, 2, None] * section[:, 0]
    q[:, :, 1] = p[:, 1, None] + section[:, 1]
    q[:, :, 2] = p[:, 0, None]
    surface = q @ R.T + origin
    m.add(surface, 9, d, uv=q)
    if planted:
        edges = surface.astype("f4")[[2, 4]][:, [0, 5]].mean(1)
        m.contacts.append(("ski", d, 0, *edges))

    def local(x, y, z):
        return origin + R @ V(x, y, z)

    m.box(local(0, 0.065, 0.044), (0.156, 0.026, 0.419), 11, 0, R)
    # Sole, upper, two brass buckles.
    m.box(local(0, 0.103, 0.045), (0.131, 0.05, 0.322), 8, 0, R)
    m.box(local(0, 0.144, 0.04), (0.129, 0.066, 0.307), 10, 0, R)
    m.ball(local(0, 0.15, 0.18), V(0.063, 0.048, 0.052), 10, 0, R)
    m.box(local(0, 0.213, -0.029), (0.132, 0.172, 0.158), 10, 0, R)
    for h, z in [(0.227, 0.054), (0.18, 0.134)]:
        m.box(local(0, h, z), (0.14, 0.027, 0.039), 11, 1, R)
    for z in (-0.162, 0.253):
        m.box(local(0, 0.096, z), (0.164, 0.091, 0.064), 11, 1, R)
        m.box(local(0, 0.145, z), (0.137, 0.025, 0.052), 35, 0, R)
    return local(0, 0.25, -0.016)


def skier(m, t):
    root, R = run(t)
    _, _, _, yaw, speed = path(t)
    bend = ease(1.37, 1.8, t)
    launch = ease(1.69, 2.24, t)
    carve = ease(2.48, 3.21, t) * ease(3.92, 3.22, t)
    push = ease(1.68, 2.27, t) * ease(2.96, 2.41, t)
    panic = ease(4.29, 4.78, t)
    peek = ease(3.96, 4.32, t) * ease(4.95, 4.49, t)
    wave = ease(0.43, 0.91, t) * ease(1.71, 1.25, t)
    bounce = 0.021 * sin(6 * t) + 0.024 * launch * sin(10 * t)
    twist = rot(yaw)
    hip = root + twist @ V(
        0.345 * carve,
        1.477 - 0.36 * bend + 0.136 * launch - 0.23 * carve + bounce,
        0.047 - 0.173 * bend + 0.092 * launch,
    )
    B = (
        twist
        @ roll(-0.39 * carve - 0.05 * wave + 0.084 * panic * sin(13 * t))
        @ tilt(0.01 + 0.26 * bend + 0.16 * push - 0.46 * panic)
    )
    head = hip + B @ V(0, 1.53 + 0.42 * bounce, 0.094)
    H = (
        twist
        @ rot(
            -0.36
            + 0.98 * ease(0.32, 1.62, t)
            + 0.59 * ease(1.6, 2.4, t)
            - 1.37 * ease(2.51, 3.59, t)
            - 1.05 * peek
            - 0.35 * panic
        )
        @ roll(-0.205 * carve + 0.13 * wave + 0.12 * peek)
        @ tilt(0.109 * wave + 0.21 * bend - 0.28 * panic)
    )
    outfit(m, hip, B, head, H, rider, "surprised" if t > 4.265 else "neutral")
    # Scarf tails stream as the pole plants and trail the head through the turn.
    for j in (0, 1):
        a = np.linspace(0, 1, 25)[:, None]
        length = 1.12 - 0.29 * j
        p = np.hstack(
            (
                -0.195 - 0.23 * a - 0.11 * np.sin(5 * a + 4 * t) * a + 0.32 * carve * a,
                0.94 - a * (0.73 - 0.71 * launch) + a * 0.094 * np.sin(8 * a - 9 * t + 2 * j),
                -0.16 - length * (0.35 + 0.66 * launch) * a,
            )
        )
        edge = unit(V(0.5, 0.4, 0) + np.zeros_like(p)) * (0.092 - 0.022 * j)
        q = np.stack((p - edge, p + edge), 1)
        m.add(q @ B.T + hip, 12, j, uv=q, closed=False)
        fringe(m, q, B, hip, 12, j)
    for d, origin, S in skis(t):
        m.soles.append((origin - 0.84 * S[:, 2], origin + 1.05 * S[:, 2]))
        ankle = bindings(m, origin, S, d, t <= 1.72)
        thigh = hip + B @ V(d * 0.15, 0.06, 0)
        knee = (thigh + ankle) * 0.5 + twist @ V(
            0.034 * d + 0.15 * carve, 0, 0.074 + 0.293 * bend + 0.09 * carve
        )
        m.leg(ankle, knee, thigh, d)
        sh = hip + B @ V(0.318 * d, 0.87, 0)
        lift = wave if d == -1 else 0
        local = V(d * (0.54 + 0.203 * carve), 0.112 + 0.355 * bend, 0.23 + 0.392 * bend - 0.99 * push)
        local = lerp(local, V(-0.84 + 0.12 * sin(22 * t), 1.35 + 0.066 * cos(19 * t), 0.215), lift)
        local = lerp(local, V(d * (0.91 + 0.13 * sin(22 * t)), 1.28 + 0.28 * d * cos(t * 22), 0.09), panic)
        hand = hip + B @ local
        elbow = (sh + hand) / 2 + B @ V(0.113 * d, -0.216, -0.118)
        m.leg(sh, elbow, hand, d)
        mitten(m, hand, elbow, d, B)
        stick = twist @ unit(V(0.14 * d, -1, -0.28 - 1.6 * launch - 0.56 * lift))
        end = hand + stick * min(1.6, (hand[1] + s * hand[2]) / max(0.01, -stick[1] - s * stick[2]))
        m.rod(hand - stick * 0.15, end, 0.018, 11, 0, 9)
        m.ball(end - 0.113 * stick, V(0.1, 0.022, 0.1), 8, 0, align(stick), 11, 6)
    return head


def tourist(m, t, z, floor, who):
    A = rot(-pi / 2 + 0.155 * sin(z))
    react = ease(6.35 + 0.03 * (who - 1), 6.59, t)
    hip = V(5.58, base + floor + 1.365, z)
    B = A @ tilt(0.12 - 0.28 * react)
    H = A @ rot(-0.07 - 0.39 * react) @ roll(0.08 * who - 0.18 * react)
    head = hip + B @ V(0, 1.53, 0.1)
    outfit(m, hip, B, head, H, guest if who == 1 else fur, "surprised" if t > 6.49 else "neutral")
    for d in (-1, 1):
        foot = hip + A @ V(0.18 * d, -1.326, 0)
        thigh = hip + A @ V(0.136 * d, 0.09, 0)
        m.leg(foot, (foot + thigh) / 2 + A @ V(0.023 * d, 0, 0.074), thigh, d)
        toe = foot + A @ V(0.07 * d, 0, 0.186)
        m.rod(foot, toe, 0.039, 8)
        m.ball(toe, 0.039, 8, n=9, m=7)
        m.soles.append((foot - up * 0.039, toe - up * 0.039))
        m.contacts.append((f"guest{z}/{floor}", d, 0, foot - up * 0.039, toe - up * 0.039))
        sh = hip + B @ V(0.33 * d, 0.9, 0)
        hand = hip + B @ V(
            0.449 * d - 0.248 * react * (d == -1),
            0.66 + 0.24 * react if d == 1 else 0.126 + react * 1.22,
            0.44 if d == 1 else 0.17,
        )
        m.leg(sh, (sh + hand) / 2 + B @ V(0.13 * d, -0.23, -0.09), hand, d)
        mitten(m, hand, sh, d, B)
    cup = hand + A @ V(-0.175, -0.118, 0.04)
    m.shape(
        cup,
        [0.01, 0.114, 0.135, 0.151, 0.152, 0.135, 0.133],
        [0, 0, 0.023, 0.228, 0.24, 0.24, 0.208],
        13,
        0,
        A,
        24,
    )
    m.ball(cup + up * 0.212, V(0.135, 0.011, 0.135), 10, 0, A, 25, 7)
    for j in range(10):

        def loop(k):
            return cup + A @ V(0.125 + 0.104 * sin(pi * k / 10), 0.121 + 0.082 * cos(pi * k / 10), 0)

        m.rod(loop(j), loop(j + 1), 0.019, 13, 0, 7)
    return cup


@lru_cache(None)
def grooves():
    clock = np.arange(1.74, 5.92, 0.008)
    origin = []
    side = []
    for t in clock:
        root, R = run(t)
        origin.append(root)
        side.append(R[:, 0])
    return clock, np.array(origin), np.array(side)


def trail(m, t):
    clock, o, side = grooves()
    n = np.searchsorted(clock, t)
    if n < 2:
        return
    for d in (-1, 1):
        for k, pos in [(40, [-0.096, -0.045, 0.056, 0.091]), (42, [0.085, 0.121])]:
            points = (
                o[:n, None, :]
                + side[:n, None, :] * (d * (0.207 + np.array(pos)[None, :, None]))
                + up * (0.008 if k == 40 else 0.009)
            )
            uv = np.zeros_like(points)
            uv[:, :, 0] = np.linspace(0, 1, len(pos))
            m.add(points, k, n=uv * 0 + unit(V(0, 1, s)), uv=uv, closed=False)


def crack(m, t):
    if t < 3.69:
        return
    rng = np.random.default_rng(411)

    def line(x, z, w, t0, speed):
        r = np.sqrt(np.diff(x) ** 2 + np.diff(z) ** 2)
        f = np.r_[0, np.cumsum(r)]
        spread = np.clip((t - t0 - f / speed) * 21, 0, 1)
        if spread.max() <= 0:
            return
        side = unit(np.column_stack((np.gradient(z), np.zeros_like(x), -np.gradient(x))))
        p = np.column_stack((x, height(z) + 0.017, z))
        side *= w * spread[:, None] * (1 + 0.88 * ease(4.33, 4.77, t))
        side[:, 1] = -s * side[:, 2]
        for k, a, b in [(41, -1, 1), (42, 1, 1.51)]:
            q = np.stack((p + side * a, p + side * b), 1)
            uv = np.zeros_like(q)
            uv[:, 1, 0] = 1
            m.add(q, k, uv=uv, closed=False)

    for d in (-1, 1):
        x = -2.56 + d * np.arange(0, 16, 0.077)
        z = (
            11.5
            + 0.96 * np.sin(0.59 * x)
            + 0.438 * np.sin(1.88 * x)
            + 0.181 * np.sin(5.2 * x)
            + 0.076 * np.sin(13 * x)
        )
        line(x, z, 0.087, 3.8, 27)
        for i in [9, 31, 53, 81, 121, 147]:
            n = 24
            line(
                x[i] + d * np.arange(n) * 0.044 + rng.normal(0, 0.039, n),
                z[i] + np.arange(n) * rng.choice([-1, 1]) * 0.089 + rng.normal(0, 0.071, n),
                0.045,
                3.84 + i * 0.004,
                12,
            )
    z = np.arange(14, 10.48, -0.093)
    line(-2.56 + 0.083 * np.sin(17 * z), z, 0.067, 3.69, 23)


def blocks(m, t, fx):
    if t < 4.42:
        return
    f = front(t)
    rng = np.random.default_rng(84)
    r = rng.uniform
    for i in range(len(chunks())):
        big = i < 15
        x = (i - 7) * 2.12 if big else r(-15, 15)
        w = r(1.16, 1.57) if big else r(0.14, 0.66)
        z = f + 0.51 * sin(x * 0.72) + 0.32 * sin(x * 2.86)
        start = 4.53 + 0.012 * abs(x) if big else r(4.6, 4.89)
        lift = ease(start, start + 0.31, t)
        spin = (f - 11) * r(0.19, 0.65)
        if big:
            z += 0.95
            h = -0.81 + lift * (1.12 + 0.24 * sin(i + 6 * t))
            size = V(w * 1.22, 0.47, 1.08) * (1 - 0.68 * ease(4.9, 5.53, t))
            R = tilt(0.34 + (f - 11) * 0.19) @ roll(lift * 0.27 * sin(i + t * 6))
        else:
            z += lift * (r(-0.12, 3.54) + 0.48 * sin(spin))
            bounce = abs(sin(spin + i))
            h = -1 + lift * (1.13 + w * bounce * 1.77)
            size = V(w * 1.28, w * r(0.241, 0.48), w * r(0.69, 1.16)) * lift
            R = rot(x * 0.26) @ tilt(spin) @ roll(0.83 * sin(spin + i))
        if lift > 0:
            if big:
                h -= 0.48 * (1 - lift)
            center = world(x, h, z)
            decay = ease(5.04 + 0.003 * i, 5.55 + 0.004 * i, t)
            slab(m, i, center, size * (1 - 0.86 * decay), R)
            if big or i % 4 == 0:
                u = ease(start + 0.22, start + 0.81, t)
                edge = center + R @ (size * V(0.81, 0.8, 0.24))
                if 0 < u < 1:
                    a, b, c, d = flakes[:4, i : i + 10]
                    dust = edge + u * np.stack((2 * a - 1, 2.1 * b - 1.6 * u, -2.4 * c), 1)
                    fx.emit(dust, (0.076 + 0.28 * u) * d, 0.65 * sin(pi * u), 1, a)
                    slab(m, (i + 1) % len(chunks()), dust[0], size * (0.32 * sin(pi * u)), R @ tilt(4 * u))


rng = np.random.default_rng(268)
u = rng.random
spray = u((8, 3600))
waves = u((9, 790))
flakes = u((6, 2500))


def particles(t, cups):
    arrays = []

    def emit(x, y, z, r, alpha, kind, id):
        a = np.array(np.broadcast_arrays(x, y, z, r, alpha, kind, id)).T
        arrays.append(a[(a[:, 4] > 0.001) & (a[:, 3] > 0.0001)])

    if 1.77 < t < 5.91:
        a, b, c, d, e, g, i, j = spray
        born = 1.8 + a * 3.92
        age = t - born
        x, y, z, yaw, speed = path(born).T
        thrust = np.exp(-(((born - 3.24) / 0.42) ** 2))
        side = np.where(b < 0.6, -1, 1)
        push = side * (0.21 + age * (0.37 + 3.1 * c + 2.7 * thrust))
        lift = age * ((1.5 + 5 * d) * (1 + 0.54 * thrust) - 12 * age)
        zz = z - push * np.sin(yaw) + age * (e * 2 - 1.6)
        xx = x + push * np.cos(yaw) + age * (g - 0.5)
        fog = i < 0.24
        # Fine crystals peel off the leading edge before the larger tail wash.
        edge = j < 0.28
        xx += edge * np.sin(yaw) * 1.03
        zz += edge * np.cos(yaw) * 1.03
        lift = np.where(edge, 0.29 * lift, lift)
        emit(
            xx,
            height(zz) + lift,
            zz,
            (0.016 + 0.046 * j) * np.where(fog, 3.6, 1) * np.where(edge, 0.69, 1),
            np.clip(lift * 9, 0, 1) * np.minimum(1, speed * 0.18) * np.where(fog, 0.33, 0.93),
            np.where(fog, 1, 0),
            i,
        )
    if 4.55 < t < 7.88:
        a, b, c, d, e, g, i, j, h = waves
        f = front(t)
        growth = ease(4.58, 5.32, t)
        size = growth * (1 + 1.93 * ease(5.25, 6.83, t))
        x = (a - 0.5) * (28 + size * 5)
        spin = f * 0.36 + j * 6.28
        z = f - size * (b * 6 - 0.09) + 1.08 * np.sin(0.58 * x) + size * np.sin(spin) * 0.67
        y = height(z) + size * (0.15 + c * 4.77 + np.cos(spin) * 0.8 + 1.2 * np.sin(0.65 * x))
        rad = size * (0.79 + 1.48 * d)
        emit(
            x,
            y,
            z,
            rad,
            (0.24 + 0.54 * e) * growth * ease(7.36, 6.91, t) * np.clip((69 - z) / 5 + 0.36, 0, 1),
            1,
            i,
        )
        # Low rolling spindrift hides the seams where new fragments break through.
        r = 1.28 + size * 0.7
        curl = spin * 1.2
        xx = (a - 0.5) * 36
        zz = f + (0.57 + b * 2.7 + np.cos(curl) * 0.78) * growth
        yy = height(zz) + (0.14 + g * 1.67 + 0.76 * np.sin(curl)) * growth
        emit(xx, yy, zz, r * (0.31 + 0.55 * e) * growth, 0.49 * growth * ease(6.31, 5.67, t), 1, h)
        a, b, c, d, e, g = flakes
        z = f + size * (b * 2.7 - 1)
        y = height(z) + size * (0.01 + c * 5.87 + np.cos(z * 0.54 + g * 35) * 0.86)
        emit((a - 0.5) * 35, y, z, size * (0.013 + 0.086 * d**4), 0.74 * growth * ease(7.42, 6.91, t), 0, e)
    if t > 6.94:
        a, b, c, d, e, g = flakes
        emit(
            9.6 + (a - 0.5) * 26,
            base + 14.5 + 10 * b - (t - 7) * (2 + c * 2),
            74 + (d - 0.5) * 19,
            0.009 + 0.039 * e**4,
            ease(6.96, 7.26, t) * ease(9.0, 7.53, t) * 0.86,
            0,
            g,
        )
        a = np.linspace(0, 1, 44)
        age = (t * 0.61 + a) % 1
        emit(
            9.6 + age * 0.64 + 0.07 * np.sin(19 * age + t * 7),
            base + 17.85 + age * 2.9,
            74 + 0.12 * np.cos(11 * age),
            0.207 + 0.521 * age,
            (1 - age) * 0.49,
            3,
            a,
        )
    for cup in cups:
        a = np.linspace(0, 1, 17)
        age = (t * 1.78 + a) % 1
        emit(
            cup[0] - 0.048 * np.sin(age * 10 + t * 3),
            cup[1] + 0.259 + age * 0.533,
            cup[2] + age * 0.184,
            0.067 + age * 0.064,
            (1 - age) * 0.251,
            2,
            a,
        )
    if arrays:
        return np.vstack(arrays).astype("f4")


def background(m, fx, t):
    for top in pots:
        fx.smoke(top, t + top[0], 1.22 + 0.27 * sin(top[0]))
    fx.smoke(V(9.6, base + 17.89, 74), t, 1.17)
    a = V(-106, base + 12, 82)
    b = V(-93, 44, -49)
    o = lerp(a, b, 0.284 + 0.246 * sin(0.102 * t - 0.18))
    for y, w, h, d, k in [
        (-2, 2.65, 2.58, 2.79, 32),
        (-1.62, 2.71, 1.34, 2.81, 34),
        (-0.71, 2.88, 0.29, 2.96, 24),
        (-0.27, 0.17, 0.91, 0.17, 35),
    ]:
        m.box(o + up * y, (w, h, d), k)
    for x in (-1.35, 1.35):
        for z in (-1.37, 0, 1.37):
            m.box(o + V(x, -1.62, z), (0.086, 1.4, 0.091), 35)
    for j in range(3):
        q = V(-97 + t * 1.16 + j * 1.82, base + 17 + 0.93 * j + 0.54 * sin(t), 73 + 5 * sin(0.56 * t + j))
        for d in (-1, 1):
            m.rod(q, q + V(0.136, 0.35 * cos(9 * t + j), 0.42 * d), 0.049, 35, 0, 7)
    for origin in [V(-99, base, 78), V(3, base, 99)]:
        prev = origin + up * 3.41
        for x in (0, 5.6):
            m.rod(origin + V(x, 0, 0), origin + V(x, 3.55, 0), 0.083, 44)
        for j in range(1, 9):
            c = origin + V(0.7 * j, 3.41 - 0.42 * sin(j * pi / 8), 0)
            m.rod(prev, c, 0.027, 35)
            if j % 3:
                A = tilt(0.18 + 0.19 * sin(4 * t + j))
                m.box((prev + c) / 2 - A[:, 1] * 0.482, (0.566, 0.973, 0.053), 36, j % 2, A)
            prev = c
    for j, (x, z, h) in enumerate(
        [
            (-82, 18, 8),
            (-92, 45, 7),
            (-82, 46, 9),
            (-83, 61, 6),
            (6, 1.85, 3.1),
            (-5, 25, 7),
            (4.14, 40, 8.5),
            (-8, 18, 3.8),
        ]
    ):
        u = (t * 0.63 + 0.41 * j) % 1
        a, b, c, d, e = flakes[:5, :43]
        pos = world(x, 0.65 * h, z) + np.stack(
            (u * (a * 2 + 0.97) + 0.103, 1.3 * u * b - 4 * u * u, (c - 0.5) * 2 * u + 0.093 * h), 1
        )
        fx.emit(pos, (0.052 + 0.28 * d) * (0.67 + u), 0.68 * sin(u * pi) ** 2, 2, e)


def animate(m, t):
    fx = m.air
    background(m, fx, t + 34.6)
    if m.shot == "freeze":
        m.uniforms.update(tm=0.0, front=front(0))
        skier(m, 1.48)
        return
    m.uniforms.update(front=front(t), normalBlend=0.95 if t > 4.58 else 0.61, glint=(t - 1.23) * 1.6)
    cups = []
    if t < 6.26:
        skier(m, t)
        trail(m, t)
        crack(m, t)
        blocks(m, t, fx)
    elif t < 7.37:
        blocks(m, t, fx)
    if t > 5.34:
        for i, z in enumerate([58.5, 62.5, 66.5, 70.5, 74.5]):
            cups.append(tourist(m, t, z, 6.289, 1 + i % 2))
        for i, z in enumerate([62.5, 66.5, 70.5]):
            tourist(m, t, z, 1.939, 2 - i % 2)
    if t > 7.19:
        growth = ease(7.19, 7.42, t)
        for i in range(24):
            angle = i * 2.4
            x = cos(angle)
            z = sin(angle)
            r = 0.716 / max(abs(x), abs(z))
            q = V(9.6 + x * r, base + 15.32 + 0.079 * cos(i * 13.4), 74 + z * r)
            m.ball(q, V(0.328, 0.265 + 0.036 * sin(i * 1.99), 0.324) * growth, 24, n=14, m=8)
    cloud = particles(t, cups)
    if cloud is not None:
        fx.emit(cloud[:, :3], *cloud[:, 3:].T)


flight_shot = Shot(
    "flight",
    0,
    flight(),
    sd=0.126,
    light="alpine",
    shadow=((0, -8, 36), 62),
    fast=((2.13, 3.44), (4.92, 7.35)),
    rush=((170 / 30, 213 / 30),),
)
scene = Scene(
    length=310 / 30,
    fps=30,
    shots=[flight_shot, freeze],
    audio_start=34.6,
    world=world_mesh,
    animate=animate,
    cast=(rider, guest, fur),
    signs=("•   G R A N D   H O T E L   •", "SILENCE", "BAKERY"),
    shader=Path(__file__).with_name("slope.glsl").read_text(encoding="utf-8"),
    cues=[
        (0.22, "chime"),
        (1.69, "click"),
        (1.7, "ski"),
        (2.25, "pass"),
        (3.24, "pass"),
        (3.724, "crack"),
        (3.724, "thump"),
        (4.41, "rumble"),
        (4.598, "thump"),
        (4.81, "thump"),
        (5.69, "pass"),
        (6.11, "pass"),
        (6.514, "chime"),
        (6.79, "pass"),
        (7.193, "thump"),
        (7.37, "step"),
        (8.714, "chime"),
    ],
)
