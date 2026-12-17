"""Use geometric masks for correspondence, graded pixels for light and rig contacts for slip."""

import json

import cv2 as cv
import numpy as np
from scipy.spatial import cKDTree

from ..camera import metrics, project
from ..review import decode


def _report(group, name, ok, details):
    print(f"{group:7} {name:16} {'PASS' if ok else 'FAIL'}  {details}")
    return bool(ok)


def _head(renderer, spec):
    y, x = np.where(renderer._head_mask(spec))
    w, h = (int(np.ptp(x) + 1), int(np.ptp(y) + 1)) if len(y) else (0, 0)
    ratio = w / max(h, 1)
    lo, hi = spec.band
    ok = _report("head", spec.name, lo <= ratio <= hi, f"{w}/{h} = {ratio:.4f}, target {lo}-{hi}")
    return dict(width=w, height=h, ratio=ratio, band=spec.band, passed=ok)


def _pairs(frame, mask, idx):
    face = mask[:, :, 0] == idx
    rim = np.argwhere(face & (mask[:, :, 1] > 0))
    inner = np.argwhere(face & (mask[:, :, 2] > 0))
    if not len(rim) or not len(inner):
        return []
    width = np.ptp(np.where(face)[1]) + 1
    dist, near = cKDTree(inner).query(rim, k=17, distance_upper_bound=0.15 * width)
    keep = np.isfinite(dist[:, -1])
    if not keep.any():
        return []

    def y(coords):
        rgb = frame[coords[..., 0], coords[..., 1], ::-1] / 255.0
        return np.where(rgb < 0.081, rgb / 4.5, ((rgb + 0.099) / 1.099) ** (1 / 0.45)) @ [
            0.2126,
            0.7152,
            0.0722,
        ]

    return np.column_stack((y(rim[keep]), np.median(y(inner[near[keep]]), axis=1)))


def _rim(renderer, frames, cap):
    scene = renderer.scene
    values = {s.name: [] for s in scene.cast}
    for f in frames[::6]:
        frame = renderer.draw(f, still=True)
        if cap is not None:
            cap.set(cv.CAP_PROP_POS_FRAMES, f - frames.start)
            ok, frame = cap.read()
            if not ok:
                raise ValueError(f"Missing video frame {f}")
            frame = cv.resize(frame, (renderer.w, renderer.h), interpolation=cv.INTER_AREA)
        mask = renderer._mask()
        mask[int(0.58 * renderer.h) : int(0.79 * renderer.h)] = 0
        for idx, name in enumerate(values, 1):
            values[name].extend(_pairs(frame, mask, idx))
    results = {}
    for name, pairs in values.items():
        edge = inside = gain = 0.0
        if pairs:
            a, b = np.array(pairs).T
            edge, inside = np.median(a), np.median(b)
            gain = 100 * np.median(a / np.maximum(b, 1e-6) - 1)
        ok = _report(
            "rim",
            name,
            len(pairs) > 0 and gain >= 20,
            f"Y {edge:.3f} vs {inside:.3f}, paired {gain:+.1f}% ({len(pairs)} px)",
        )
        results[name] = dict(rim_y=edge, cheek_y=inside, gain_pct=gain, samples=len(pairs), passed=ok)
    return results


def _screen(points, vp):
    clip = np.asarray(points) @ vp[:, :3].T + vp[:, 3]
    return clip[:, :2] / np.maximum(0.001, clip[:, 3:]) * [540, 960]


def _contacts(scene, shot, frames):
    fixed = {}
    rows = []
    for f in frames:
        t = f / scene.fps
        eye, B, _, vp, _ = project(shot.spline(t))
        m = scene.geometry(t, eye, shot)
        for actor, side, plant, heel, toe in m.contacts:
            key = (actor, side, plant)
            if key not in fixed or f > fixed[key][0] + 1:
                fixed[key] = (f, np.array([heel, toe], float))
            prev, ref = fixed[key]
            fixed[key] = (f, ref)
            coords = _screen(ref, vp)
            if np.any((ref - eye) @ (-B[:, 2]) < 0.06) or np.all(np.any(abs(coords) > [600, 1060], axis=1)):
                continue
            actual = np.array([heel, toe], "f4").astype(float)
            screen = _screen(actual, vp)
            errors = np.linalg.norm(screen - coords, axis=1)
            rows.append(
                dict(
                    frame=f,
                    actor=actor,
                    side=side,
                    plant=int(plant),
                    held=prev == f - 1,
                    world=actual.tolist(),
                    screen=screen.tolist(),
                    heel_px=errors[0],
                    toe_px=errors[1],
                )
            )
    return rows


def _save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def check(renderer, dest, video=None):
    scene = renderer.scene
    frames = scene.frames()
    data = {}
    cap = None
    if video:
        data["audio"] = decode(video)
        cap = cv.VideoCapture(str(video))
    try:
        if cap is not None:
            count = round(cap.get(cv.CAP_PROP_FRAME_COUNT))
            if cap.get(cv.CAP_PROP_FPS) != scene.fps:
                raise ValueError("Video must have the scene frame rate")
            if count != len(frames):
                matches = [scene.frames(s.name) for s in scene.shots if len(scene.frames(s.name)) == count]
                if len(matches) != 1:
                    raise ValueError("Expected the whole movie or a uniquely sized shot")
                frames = matches[0]
        data["head"] = {s.name: _head(renderer, s) for s in scene.cast}
        data["rim"] = _rim(renderer, frames, cap)
    finally:
        if cap is not None:
            cap.release()
    data["camera"] = {}
    rows = []
    for shot in scene.shots:
        times = scene.frames(shot.name)
        if times.start not in frames:
            continue
        v = metrics(shot, np.array(times) / scene.fps)
        jerk, angle = v["isolated_jerk_pct"], v["isolated_rotation_deg"]
        v["passed"] = _report(
            "camera",
            shot.name,
            jerk < 5 and angle < 0.1,
            f"v {v['speed']:.2f} a {v['acceleration']:.2f} jerk {v['jerk']:.2f} rotation {v['rotation_step_degrees']:.3f} deg/frame, isolated {jerk:.3f}% / {angle:.4f} deg",
        )
        data["camera"][shot.name] = v
        rows.extend(_contacts(scene, shot, times))
    peak = max((max(x["heel_px"], x["toe_px"]) for x in rows), default=0.0)
    held = sum(x["held"] for x in rows)
    ok = _report(
        "feet",
        "1080x1920",
        peak < 2 and (held > 0 or not scene.cast),
        f"{len(rows)} samples, {held} held, max {peak:.6f} px",
    )
    data["feet"] = dict(max_px=peak, samples=len(rows), held=held, passed=ok)
    _save(dest / "feet.json", dict(**data["feet"], contacts=rows))
    data["passed"] = ok and all(
        r["passed"] for group in ("head", "rim", "camera") for r in data[group].values()
    )
    _save(dest / "checks.json", data)
    return data


def summarize(results, out):
    ok = all(r["passed"] for r in results.values())
    if "" not in results:
        tracks = []
        for name in results:
            rows = json.loads((out / name / "feet.json").read_text(encoding="utf-8"))["contacts"]
            tracks.append({(r["frame"], r["side"], r["plant"]): np.array(r["screen"]) for r in rows})
        same = bool(tracks[0]) and all(t.keys() == tracks[0].keys() for t in tracks)
        peak = max(
            (np.linalg.norm(t[k] - tracks[0][k], axis=1).max() for t in tracks for k in t if k in tracks[0]),
            default=0.0,
        )
        ok &= _report(
            "feet", "across variants", same and peak < 2, f"same contacts={same}, max {peak:.6f} px"
        )
        _save(out / "checks.json", dict(variants=results, same_contacts=same, max_swap_px=peak, passed=ok))
    print("PASS" if ok else "FAIL", out / "checks.json")
    return int(not ok)
