from pathlib import Path

import cv2 as cv
import numpy as np

from ..audio import _meter


def decode(path):
    lufs, peak = _meter(["-i", str(path), "-map", "0:v:0", "-map", "0:a:0"])
    print(f"Decoded video and audio | {lufs} LUFS-I | {peak} dBTP")
    return dict(lufs=lufs, peak_dbtp=peak)


def save(path, image):
    opts = [cv.IMWRITE_JPEG_QUALITY, 96] if Path(path).suffix == ".jpg" else []
    if not cv.imwrite(str(path), image, opts):
        raise OSError(path)


def grid(items, path, cols=5):
    cols = min(cols, len(items))
    h, w = items[0][1].shape[:2]
    grid = np.full(
        (((len(items) + cols - 1) // cols) * (h + 5) + 5, cols * (w + 5) + 5, 3), [42, 24, 18], np.uint8
    )
    for i, (label, img) in enumerate(items):
        x = 5 + i % cols * (w + 5)
        y = 5 + i // cols * (h + 5)
        cell = grid[y : y + h, x : x + w]
        cell[:] = img
        for stroke, c in [(4, (0, 0, 0)), (1, (255, 255, 255))]:
            cv.putText(cell, label, (7, 26), 0, 0.64, c, stroke, 16)
    save(path, grid)
    print(path)


def sheet(path):
    path = Path(path)
    decode(path)
    cap = cv.VideoCapture(str(path))
    try:
        if not cap.isOpened():
            raise ValueError(f"Cannot open {path}")
        fps = cap.get(cv.CAP_PROP_FPS)
        items = []
        f = 0
        while cap.grab():
            if f == round(len(items) * fps):
                ok, im = cap.retrieve()
                if not ok:
                    raise ValueError(f"Frame {f} did not decode")
                items.append((f"{len(items)}s", cv.resize(im, (216, 384), interpolation=cv.INTER_AREA)))
            f += 1
        if not items or f != round(cap.get(cv.CAP_PROP_FRAME_COUNT)):
            raise ValueError(f"Incomplete decode at {f}")
        print(f"{f} frames at {fps:g} fps")
        grid(items, path.with_name("sheet.jpg"), 9)
    finally:
        cap.release()
