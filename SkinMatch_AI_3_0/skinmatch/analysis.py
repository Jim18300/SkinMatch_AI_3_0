from pathlib import Path
from io import BytesIO
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps

ZONES = [
    "额头 · Forehead",
    "画面左颊 · Left of image",
    "画面右颊 · Right of image",
    "鼻部 · Nose",
    "下巴 · Chin",
]


def analyze(raw, front=True):
    with Image.open(BytesIO(raw)) as im:
        if im.width * im.height > 25000000:
            raise ValueError("请压缩至 2500 万像素以内 / Resize to 25 MP or less")
        im.thumbnail((1280, 1280))
        rgb = np.array(ImageOps.exif_transpose(im).convert("RGB"))
    h, w = rgb.shape[:2]
    model = cv.FaceDetectorYN.create(
        str(Path(__file__).with_name("face.onnx")), "", (w, h), 0.8
    )
    _, faces = model.detect(cv.cvtColor(rgb, cv.COLOR_RGB2BGR))
    if faces is None or len(faces) != 1:
        raise ValueError("请拍摄一张清晰的单人照 / Use a clear single-person portrait")
    f = faces[0]
    eyes = f[4:8].reshape(2, 2)
    d = np.linalg.norm(eyes[1] - eyes[0])
    if d < 43:
        raise ValueError("请靠近镜头 / Move closer")
    x, y = eyes.mean(axis=0)
    a, b = eyes[1] - eyes[0]
    M = cv.getRotationMatrix2D(
        (float(x), float(y)), float(np.degrees(np.arctan2(b, a))), float(150 / d)
    )
    M[:, 2] += [220 - x, 205 - y]
    nose = M @ np.r_[f[8:10], 1.0]
    if front and abs(nose[0] - 220) > 43:
        raise ValueError("请正对镜头或标为侧脸 / Face forward or label as side view")
    img = cv.warpAffine(rgb, M, (440, 500))
    L, A, B = cv.split(cv.cvtColor(img, cv.COLOR_RGB2LAB))
    masks = []
    for cx, cy, rx, ry in [
        (220, 117, 95, 43),
        (121, 284, 53, 44),
        (319, 284, 53, 44),
        (220, 270, 27, 40),
        (220, 420, 58, 25),
    ]:
        mask = np.zeros_like(L)
        cv.ellipse(mask, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
        masks.append(mask.astype(bool))
    skin = np.logical_or.reduce(masks)
    valid = (L > 22) & (L < 248)
    if valid[skin].mean() < 0.86 or cv.Laplacian(L, cv.CV_32F)[skin].var() < 4:
        raise ValueError("请在均匀光线下对焦重拍 / Refocus in even light")
    # Relative redness proxy: a* corrected for some yellow cast, standardized face scale.
    red = A.astype(float) - 128 - 0.30 * (B.astype(float) - 128)
    points = []
    scores = []
    counts = []
    contrast = red - cv.GaussianBlur(red, (0, 0), 7)
    for m in masks:
        region = m & valid
        if region.sum() < m.sum() * 0.65:
            raise ValueError("面部未完整入镜 / Include the full face")
        scores.append(round(float(np.clip(np.mean(red[region]) * 3 + 12, 0, 100)), 1))
        seed = (
            (cv.GaussianBlur(contrast, (5, 5), 0) > 4.5) & region & (red > 8)
        ).astype("uint8")
        n, _, stats, centers = cv.connectedComponentsWithStats(seed)
        before = len(points)
        for (_, _, bw, bh, area), (px, py) in zip(stats[1:], centers[1:]):
            if 12 <= area <= 240 and 0.48 < bw / bh < 2.1 and area / (bw * bh) > 0.38:
                points.append([int(px), int(py)])
        counts.append(len(points) - before)
    out = BytesIO()
    Image.fromarray(rgb).save(out, "JPEG", quality=94)
    return out.getvalue(), dict(
        red=round(sum(scores) / 5, 1),
        spots=len(points),
        zones=scores,
        counts=counts,
        points=points,
        M=M.tolist(),
        light=int(np.median(L[skin])),
        tone=int(np.median(B[skin])),
        scale=int(d),
    )


def preview(path, result):
    img = np.asarray(Image.open(path).convert("RGB"))
    if "M" not in result:
        return img
    img = cv.warpAffine(img, np.array(result["M"]), (440, 500))
    for p in result["points"]:
        cv.circle(img, tuple(p), 10, (15, 244, 213), 2, cv.LINE_AA)
    return img
