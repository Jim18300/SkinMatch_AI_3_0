"""SkinMatch AI 4.1 image-analysis demo.

Classical computer-vision heuristics estimate visible acne-like spot candidates and
visible redness patterns. This is NOT a trained or clinically validated model.
"""
from collections import Counter
from datetime import datetime
from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageOps

ZONE_BOXES = {
    "额头": (0.20, 0.08, 0.80, 0.28),
    "左脸颊": (0.06, 0.38, 0.45, 0.72),
    "右脸颊": (0.55, 0.38, 0.94, 0.72),
    "鼻部": (0.40, 0.34, 0.60, 0.70),
    "下巴": (0.28, 0.72, 0.72, 0.94),
}
ZONE_EN = {
    "额头": "Forehead", "左脸颊": "Left cheek", "右脸颊": "Right cheek",
    "鼻部": "Nose", "下巴": "Chin",
}
REDNESS_LABELS = {
    "R0": "未见明显泛红 / No obvious visible redness",
    "R1": "局部泛红 / Localized redness",
    "R2": "较广泛泛红 / More diffuse redness",
    "R3": "局部与广泛泛红并存 / Mixed localized and diffuse redness",
    "UNKNOWN": "暂无法判断 / Unable to assess",
}
ACNE_PATTERN_LABELS = {
    "INFLAMMATORY_DOMINANT": "红色痘痘候选点较多 / More red spot candidates",
    "COMEDONE_LIKE_DOMINANT": "深色小点候选较多 / More dark spot candidates",
    "MIXED": "两类候选点均有 / Mixed spot candidates",
    "NO_CLEAR_CANDIDATES": "未识别到明显候选点 / No obvious spot candidates detected",
    "UNKNOWN": "暂无法分析 / Unable to assess",
}


def _brightness_label(value):
    if value < 65:
        return "偏暗 / Dark"
    if value > 205:
        return "偏亮 / Bright"
    return "适中 / Suitable"


def _sharpness_label(value):
    if value < 45:
        return "可能模糊 / Possibly blurry"
    if value < 110:
        return "一般 / Fair"
    return "较清晰 / Clear"


def _detect_face(gray):
    base = cv2.data.haarcascades
    cascade = cv2.CascadeClassifier(base + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5,
        minSize=(max(60, gray.shape[1] // 9), max(60, gray.shape[1] // 9)),
    ) if not cascade.empty() else []
    if len(faces):
        return max(faces, key=lambda f: f[2] * f[3])
    return None


def _skin_mask(face_rgb):
    """Broad, intentionally permissive skin-colour mask for a face crop."""
    h, w = face_rgb.shape[:2]
    ycrcb = cv2.cvtColor(face_rgb, cv2.COLOR_RGB2YCrCb)
    y, cr, cb = cv2.split(ycrcb)
    broad = (cr >= 112) & (cr <= 198) & (cb >= 62) & (cb <= 155) & (y >= 35) & (y <= 248)
    ellipse = np.zeros((h, w), dtype=np.uint8)
    cv2.ellipse(ellipse, (w // 2, int(h * 0.52)), (int(w * 0.47), int(h * 0.49)), 0, 0, 360, 255, -1)
    mask = (broad.astype(np.uint8) * 255) & ellipse
    if float(mask.mean() / 255.0) < 0.12:
        mask = ellipse.copy()
        mask[(y < 35) | (y > 248)] = 0
    # Exclude a narrow eye/brow band to reduce obvious false positives.
    mask[int(h * 0.29):int(h * 0.40), :] = 0
    return mask


def _component_count(binary, min_area=4, max_area=180):
    binary = cv2.morphologyEx(binary.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    binary = cv2.dilate(binary, np.ones((3, 3), np.uint8), iterations=1)
    n, labels, stats, centroids = cv2.connectedComponentsWithStats(binary, 8)
    boxes = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < min_area or area > max_area:
            continue
        ratio = w / max(h, 1)
        if ratio < 0.35 or ratio > 2.8:
            continue
        boxes.append((int(x), int(y), int(w), int(h), int(area)))
    # Merge nearby components that likely belong to one spot.
    merged = []
    for box in sorted(boxes, key=lambda b: b[4], reverse=True):
        x, y, w, h, area = box
        cx, cy = x + w / 2, y + h / 2
        if any(abs(cx - (bx + bw / 2)) < 5 and abs(cy - (by + bh / 2)) < 5 for bx, by, bw, bh, _ in merged):
            continue
        merged.append(box)
    return len(merged), merged


def _acne_candidate_analysis(face_rgb):
    """Count visible red and dark spot candidates; these are not confirmed acne lesions."""
    # Normalize face crop dimensions so candidate thresholds are more consistent.
    face = cv2.resize(face_rgb, (420, 500), interpolation=cv2.INTER_AREA)
    mask = _skin_mask(face) > 0
    lab = cv2.cvtColor(face, cv2.COLOR_RGB2LAB)
    hsv = cv2.cvtColor(face, cv2.COLOR_RGB2HSV)
    gray = cv2.cvtColor(face, cv2.COLOR_RGB2GRAY)

    # Red/inflamed-looking candidates: local redness contrast plus hue/saturation support.
    a_channel = lab[:, :, 1]
    local_a = cv2.medianBlur(a_channel, 9).astype(np.int16)
    redness_delta = a_channel.astype(np.int16) - local_a
    hue = hsv[:, :, 0]
    sat = hsv[:, :, 1]
    red_hue = ((hue <= 12) | (hue >= 170)) & (sat >= 35)
    red_mask = mask & (redness_delta >= 6) & (a_channel >= 132) & (red_hue | (redness_delta >= 11))
    red_count, red_boxes = _component_count(red_mask, min_area=4, max_area=220)

    # Dark/comedone-like candidates: local dark contrast; this cannot confirm blackheads.
    local_bg = cv2.GaussianBlur(gray, (0, 0), 5)
    dark_delta = local_bg.astype(np.int16) - gray.astype(np.int16)
    dark_mask = mask & (dark_delta >= 17) & (gray <= 190)
    dark_count, dark_boxes = _component_count(dark_mask, min_area=4, max_area=110)

    total = min(80, red_count + dark_count)
    if total == 0:
        pattern = "NO_CLEAR_CANDIDATES"
    elif red_count >= max(2, dark_count * 1.35):
        pattern = "INFLAMMATORY_DOMINANT"
    elif dark_count >= max(2, red_count * 1.35):
        pattern = "COMEDONE_LIKE_DOMINANT"
    else:
        pattern = "MIXED"

    # Regional distribution is descriptive only; the algorithm does not diagnose lesion type.
    zone_counts = {name: 0 for name in ZONE_BOXES}
    all_boxes = [(b, "red") for b in red_boxes] + [(b, "dark") for b in dark_boxes]
    for (x, y, w, h, _), _kind in all_boxes:
        cx, cy = (x + w / 2) / 420, (y + h / 2) / 500
        if cy < 0.29:
            zone_counts["额头"] += 1
        elif cy > 0.72:
            zone_counts["下巴"] += 1
        elif 0.38 <= cy <= 0.72 and cx < 0.45:
            zone_counts["左脸颊"] += 1
        elif 0.38 <= cy <= 0.72 and cx > 0.55:
            zone_counts["右脸颊"] += 1
        elif 0.34 <= cy <= 0.70 and 0.40 <= cx <= 0.60:
            zone_counts["鼻部"] += 1

    return {
        "acne_candidate_count": total,
        "inflammatory_candidate_count": min(80, red_count),
        "comedone_like_candidate_count": min(80, dark_count),
        "acne_pattern": pattern,
        "acne_pattern_label": ACNE_PATTERN_LABELS[pattern],
        "acne_zone_counts": zone_counts,
    }


def _zone_redness_score(rgb_crop):
    if rgb_crop.size == 0 or rgb_crop.shape[0] < 8 or rgb_crop.shape[1] < 8:
        return None
    lab = cv2.cvtColor(rgb_crop, cv2.COLOR_RGB2LAB)
    ycrcb = cv2.cvtColor(rgb_crop, cv2.COLOR_RGB2YCrCb)
    gray = cv2.cvtColor(rgb_crop, cv2.COLOR_RGB2GRAY)
    a = lab[:, :, 1].astype(np.float32)
    cr, cb = ycrcb[:, :, 1], ycrcb[:, :, 2]
    skin = (cr >= 112) & (cr <= 198) & (cb >= 62) & (cb <= 155) & (gray >= 35) & (gray <= 248)
    if float(skin.mean()) < 0.12:
        skin = (gray >= 35) & (gray <= 248)
    values = a[skin]
    if values.size < 30:
        return None
    p50 = float(np.percentile(values, 50))
    p85 = float(np.percentile(values, 85))
    std = float(np.std(values))
    threshold = p50 + max(4.0, 0.65 * std)
    hotspot_ratio = float(np.mean(values > threshold))
    index = (max(0.0, p85 - p50) * 3.2) + (hotspot_ratio * 105.0) + (max(0.0, p50 - 137.0) * 0.7)
    return {"index": float(np.clip(index, 0, 100)), "hotspot_ratio": hotspot_ratio}


def _classify_redness(zones):
    usable = [z for z in zones if z.get("redness_index") is not None]
    if not usable:
        return "UNKNOWN", None
    indices = [float(z["redness_index"]) for z in usable]
    overall = float(np.clip(np.mean(indices) * 0.72 + max(indices) * 0.28, 0, 100))
    elevated = [z for z in usable if z["redness_index"] >= 34]
    localized = [z for z in usable if z.get("hotspot_ratio", 0) >= 0.16 and z["redness_index"] >= 30]
    diffuse = len(elevated) >= 3 and float(np.mean([z["redness_index"] for z in elevated])) >= 38
    local_signal = len(localized) >= 1
    if overall < 24 and not elevated:
        code = "R0"
    elif local_signal and diffuse:
        code = "R3"
    elif local_signal:
        code = "R1"
    elif diffuse or overall >= 38:
        code = "R2"
    else:
        code = "R0"
    return code, round(overall, 1)


def analyze_image_bytes(image_bytes, image_index=1, angle="front"):
    """Analyse one selfie for photo quality, visible redness and acne-like spot candidates."""
    pil = Image.open(BytesIO(image_bytes))
    pil = ImageOps.exif_transpose(pil).convert("RGB")
    original_size = pil.size
    scale = min(1.0, 1400 / max(original_size))
    if scale < 1:
        pil = pil.resize((max(1, int(pil.width * scale)), max(1, int(pil.height * scale))))
    rgb = np.asarray(pil)
    h, w = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    brightness = float(np.mean(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    face_box = _detect_face(gray)
    warnings = []
    if face_box is None:
        warnings.append("未能稳定识别人脸，请使用自然光、正面无遮挡照片。 / Face not reliably detected; use a clear front-facing photo in natural light.")
        if brightness < 65 or brightness > 205 or sharpness < 45:
            warnings.append("照片光线或清晰度可能影响结果。 / Lighting or sharpness may affect the result.")
        return {
            "image_index": image_index, "angle": angle, "resolution": f"{original_size[0]} × {original_size[1]}",
            "brightness": round(brightness, 1), "brightness_label": _brightness_label(brightness),
            "sharpness": round(sharpness, 1), "sharpness_label": _sharpness_label(sharpness),
            "face_detected": False, "redness_index": None, "redness_code": "UNKNOWN",
            "redness_class": REDNESS_LABELS["UNKNOWN"], "confidence": "LOW", "zones": [],
            "public_zones": [], "acne": None, "warnings": warnings,
        }

    x, y, fw, fh = [int(v) for v in face_box]
    x0, y0 = max(0, int(x - 0.03 * fw)), max(0, int(y - 0.02 * fh))
    x1, y1 = min(w, int(x + 1.03 * fw)), min(h, int(y + 1.04 * fh))
    face_crop = rgb[y0:y1, x0:x1]
    acne = _acne_candidate_analysis(face_crop)

    zones = []
    for label, (rx1, ry1, rx2, ry2) in ZONE_BOXES.items():
        ax1, ay1 = max(0, int((x1 - x0) * rx1)), max(0, int((y1 - y0) * ry1))
        ax2, ay2 = min(face_crop.shape[1], int((x1 - x0) * rx2)), min(face_crop.shape[0], int((y1 - y0) * ry2))
        stats = _zone_redness_score(face_crop[ay1:ay2, ax1:ax2])
        if stats:
            zones.append({"zone": label, "zone_en": ZONE_EN[label], "redness_index": round(stats["index"], 1), "hotspot_ratio": stats["hotspot_ratio"]})
    redness_code, redness_index = _classify_redness(zones)

    quality_ok = 65 <= brightness <= 205 and sharpness >= 45 and original_size[0] >= 320 and original_size[1] >= 320
    confidence = "MEDIUM" if quality_ok and len(zones) >= 4 else "LOW"
    if not quality_ok:
        warnings.append("建议使用自然光、无滤镜并保持相同距离重新拍摄。 / Use natural light, no filter and a consistent distance for better comparison.")
    if len(zones) < 4:
        warnings.append("部分面部区域无法稳定分析。 / Some facial areas could not be assessed reliably.")

    public_zones = [{"区域 / Area": f"{z['zone']} / {z['zone_en']}", "泛红指数 / Redness index": z["redness_index"]} for z in zones]
    acne["confidence"] = confidence
    acne["zone_counts_public"] = {f"{k} / {ZONE_EN[k]}": v for k, v in acne["acne_zone_counts"].items()}
    return {
        "image_index": image_index, "angle": angle, "resolution": f"{original_size[0]} × {original_size[1]}",
        "brightness": round(brightness, 1), "brightness_label": _brightness_label(brightness),
        "sharpness": round(sharpness, 1), "sharpness_label": _sharpness_label(sharpness),
        "face_detected": True, "redness_index": redness_index, "redness_code": redness_code,
        "redness_class": REDNESS_LABELS[redness_code], "confidence": confidence,
        "zones": zones, "public_zones": public_zones, "acne": acne, "warnings": warnings,
    }


def summarize_images(results):
    valid = [r for r in (results or []) if r.get("face_detected")]
    redness_valid = [r for r in valid if r.get("redness_index") is not None]
    if redness_valid:
        redness_index = round(float(np.mean([r["redness_index"] for r in redness_valid])), 1)
        codes = [r.get("redness_code", "UNKNOWN") for r in redness_valid if r.get("redness_code") != "UNKNOWN"]
        redness_code = Counter(codes).most_common(1)[0][0] if codes else "UNKNOWN"
        redness_class = REDNESS_LABELS.get(redness_code, REDNESS_LABELS["UNKNOWN"])
    else:
        redness_index, redness_code, redness_class = None, "UNKNOWN", REDNESS_LABELS["UNKNOWN"]
    acne_rows = [r.get("acne") for r in valid if isinstance(r.get("acne"), dict)]
    if acne_rows:
        acne = {
            "acne_candidate_count": int(round(np.mean([x["acne_candidate_count"] for x in acne_rows]))),
            "inflammatory_candidate_count": int(round(np.mean([x["inflammatory_candidate_count"] for x in acne_rows]))),
            "comedone_like_candidate_count": int(round(np.mean([x["comedone_like_candidate_count"] for x in acne_rows]))),
            "acne_pattern": Counter([x["acne_pattern"] for x in acne_rows]).most_common(1)[0][0],
            "confidence": "MEDIUM" if all(x.get("confidence") == "MEDIUM" for x in acne_rows) else "LOW",
        }
        acne["acne_pattern_label"] = ACNE_PATTERN_LABELS[acne["acne_pattern"]]
    else:
        acne = None
    return {
        "redness_index": redness_index, "redness_code": redness_code, "redness_class": redness_class,
        "confidence": "MEDIUM" if redness_valid and all(r.get("confidence") == "MEDIUM" for r in redness_valid) else "LOW",
        "acne": acne,
    }


def calculate_tolerance(data, image_results=None, followups=None):
    """Tolerance screen: photo redness + original stinging report + known active exposure."""
    summary = summarize_images(image_results or [])
    redness = summary["redness_index"]
    stinging = bool(data.get("stinging", False))
    active_count = int(data.get("active_product_count", 0))
    unknown_current = bool(data.get("unknown_current_product", False))
    risk_points, factors = 0, []
    urgent = any(data.get(k, False) for k in ["breathing_issue", "severe_swelling", "blistering", "severe_pain"])
    if redness is not None:
        if redness >= 60:
            risk_points += 2
            factors.append("照片中出现较明显的泛红信号。 / The photo shows stronger visible redness signals.")
        elif redness >= 35:
            risk_points += 1
            factors.append("照片中出现一定泛红信号。 / Some visible redness signals appear in the photo.")
        if summary["redness_code"] in {"R2", "R3"} and redness >= 35:
            risk_points += 1
            factors.append("泛红信号分布较广。 / Redness signals appear across multiple areas.")
    else:
        factors.append("照片无法提供可靠的泛红指数。 / The photo did not provide a reliable redness index.")
    if stinging:
        risk_points += 2
        factors.append("你反馈有明显刺痛感。 / You reported noticeable stinging.")
    if active_count >= 2:
        risk_points += 1
        factors.append("当前同时使用多款祛痘活性产品，需留意刺激叠加。 / Multiple active acne products are in use; cumulative irritation should be considered.")
    if unknown_current:
        risk_points += 1
        factors.append("其他产品成分尚未确认。 / The active ingredients in the other product have not been verified.")
    if urgent:
        level = "URGENT"
        factors.append("出现严重警示信号，需要及时获得医疗评估。 / A serious warning sign needs prompt medical assessment.")
    elif (stinging and risk_points >= 2) or risk_points >= 4:
        level = "HIGH"
    elif redness is None and risk_points < 2:
        level = "INSUFFICIENT"
    elif risk_points >= 2:
        level = "MONITOR"
    else:
        level = "LOW"

    actions = {
        "URGENT": ["不要继续自行测试或增加产品；尽快寻求医疗帮助。 / Do not continue self-testing or add products; seek medical help promptly."],
        "HIGH": ["暂不新增或叠加祛痘活性产品。 / Do not add or layer another acne active for now.", "如刺痛、泛红持续或加重，请寻求皮肤科专业意见。 / Seek dermatology advice if stinging or redness persists or worsens."],
        "MONITOR": ["先核对当前产品的成分和使用方式，避免一次叠加多种活性成分。 / Review current ingredients and use; avoid layering multiple actives at once.", "下一次在相同光线和角度下复拍。 / Retake under similar lighting and angle at the next check-in."],
        "LOW": ["本次未发现明显的刺激警示信号，但不代表产品一定适合。 / No major irritation warning signal appeared, but this does not prove product suitability.", "继续逐一使用并观察变化。 / Continue one product at a time and observe changes."],
        "INSUFFICIENT": ["照片不足以评估泛红，请重新上传清晰、自然光下的照片。 / The photo is insufficient to assess redness; upload a clear photo in natural light."],
    }[level]
    return {
        "level": level, "redness_index": redness, "redness_code": summary["redness_code"],
        "redness_class": summary["redness_class"], "confidence": summary["confidence"],
        "stinging": stinging, "active_product_count": active_count,
        "unknown_current_product": unknown_current, "factors": factors, "actions": actions, "urgent": urgent,
    }


def _parse_date(value):
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except Exception:
        return None


def detect_plateau(records, threshold=1.0):
    """Detect a possible plateau from three consecutive acne candidate-count records."""
    rows = sorted(records or [], key=lambda r: r.get("date", ""))[-3:]
    if len(rows) < 3:
        return None
    key = "acne_candidate_count" if all(r.get("acne_candidate_count") is not None for r in rows) else None
    if key is None:
        if all(r.get("lesion_count") is not None for r in rows):
            key = "lesion_count"
        elif all(r.get("redness_index") is not None for r in rows):
            key = "redness_index"
        else:
            return None
    values = [float(r[key]) for r in rows]
    limit = max(float(threshold), max(values) * 0.08)
    changes = [abs(values[i] - values[i - 1]) for i in range(1, 3)]
    return all(change <= limit for change in changes)


def calculate_acne_efficacy(baseline, current, followups=None, treatment_duration_weeks=None):
    """Compare acne-like spot candidates, not redness, between comparable photos."""
    followups = sorted(followups or [], key=lambda r: r.get("date", ""))
    base = baseline.get("acne_candidate_count") if baseline else None
    now = current.get("acne_candidate_count") if current else None
    if base is None or now is None:
        return {
            "status": "INSUFFICIENT", "change_label": "暂无法比较 / Not enough comparable data",
            "improvement_label": "暂不可计算 / Not available", "speed_label": "需要清晰照片 / Clear photo needed",
            "plateau_label": "数据不足 / Insufficient data", "delta": None, "improvement_pct": None,
            "treatment_weeks": treatment_duration_weeks, "adequate_trial": False,
            "reasons": ["需要可识别人脸且质量相近的照片，才能比较可见痘痘候选点。 / Comparable face photos are needed to compare visible acne-spot candidates."],
        }
    if not followups or len(followups) == 1:
        return {
            "status": "BASELINE", "change_label": "已建立痤疮基线 / Acne baseline established",
            "improvement_label": "等待下一次照片 / Awaiting follow-up photo", "speed_label": "需要时间序列 / Time series needed",
            "plateau_label": "尚未判断 / Not assessed", "delta": 0, "improvement_pct": None,
            "treatment_weeks": treatment_duration_weeks, "adequate_trial": False,
            "reasons": [f"初始照片识别到 {int(base)} 个可见痘痘候选点；后续会比较候选点数量及分布。 / The baseline photo detected {int(base)} visible spot candidates; future photos will be compared."],
        }

    base, now = int(base), int(now)
    delta = base - now  # positive means fewer visible candidates
    pct = (delta / base * 100.0) if base > 0 else None
    if base == 0 and now > 0:
        status = "WORSENING"
    elif base == 0:
        status = "NO_VISIBLE_BASELINE"
    elif delta >= 2 and pct is not None and pct >= 20:
        status = "IMPROVING"
    elif delta <= -2 and pct is not None and pct <= -20:
        status = "WORSENING"
    else:
        status = "STABLE"

    first_date = _parse_date(followups[0].get("date"))
    last_date = _parse_date(followups[-1].get("date"))
    elapsed_weeks = ((last_date - first_date).days / 7.0) if first_date and last_date and last_date >= first_date else 0.0
    duration = treatment_duration_weeks if treatment_duration_weeks is not None else elapsed_weeks
    adequate = bool(duration is not None and float(duration) >= 8.0)
    plateau = detect_plateau(followups)
    if status == "STABLE" and plateau is True and adequate:
        status = "PLATEAU"
    elif status == "STABLE" and adequate:
        status = "NO_RESPONSE"

    labels = {
        "IMPROVING": "可见痘痘候选点减少 / Fewer visible spot candidates",
        "WORSENING": "可见痘痘候选点增加 / More visible spot candidates",
        "STABLE": "暂未见明显变化 / No clear change yet",
        "NO_RESPONSE": "足够观察期内改善不明显 / Limited visible improvement over the observation period",
        "PLATEAU": "变化趋缓，可能进入平台期 / Possible plateau in visible change",
        "NO_VISIBLE_BASELINE": "初始照片未见明显候选点 / No clear candidates at baseline",
    }
    if pct is None:
        improvement = "基线候选点为 0，无法计算改善百分比 / Baseline count is zero; percentage unavailable"
    else:
        improvement = f"可见候选点变化 {pct:+.1f}% / Candidate-count change {pct:+.1f}%"
    if elapsed_weeks > 0:
        speed = f"{delta / elapsed_weeks:+.1f} 个候选点/周 / {delta / elapsed_weeks:+.1f} candidates/week"
    else:
        speed = "记录间隔不足 / Insufficient interval"
    plateau_label = "可能趋于平台期 / Possible plateau" if plateau is True else ("未发现明显平台期 / No clear plateau" if plateau is False else "数据不足 / Insufficient data")
    reasons = [f"初始照片：{int(baseline.get('acne_candidate_count', 0))} 个候选点；最新照片：{now} 个。 / Baseline: {int(baseline.get('acne_candidate_count', 0))}; latest: {now} visible candidates."]
    if duration is not None:
        reasons.append(f"当前产品使用/追踪时间约 {float(duration):.1f} 周。 / Estimated product-use or tracking period: {float(duration):.1f} weeks.")
    reasons.append("候选点由普通照片估算，不等于医生确认的皮损计数；变化不代表药物耐药。 / Candidate spots are estimated from ordinary photos, not clinician-confirmed lesion counts; changes do not prove drug resistance.")
    return {
        "status": status, "change_label": labels.get(status, "需要更多照片 / More photos needed"),
        "improvement_label": improvement, "speed_label": speed, "plateau_label": plateau_label,
        "delta": delta, "improvement_pct": pct, "treatment_weeks": duration, "adequate_trial": adequate,
        "baseline_count": int(baseline.get("acne_candidate_count", 0)), "current_count": now,
        "reasons": reasons,
    }


# Compatibility helpers retained for earlier prototype tests and imports.
def calculate_photo_efficacy(baseline, current, followups=None):
    return calculate_acne_efficacy(baseline, current, followups)


def calculate_efficacy(baseline, current, weeks, followups=None):
    baseline, current, weeks = int(baseline), int(current), float(weeks)
    if baseline <= 0:
        improvement = 0.0
    else:
        improvement = round((baseline - current) / baseline * 100.0, 2)
    speed = (baseline - current) / weeks if weeks > 0 else 0.0
    return {"improvement": improvement, "speed_label": f"{speed:.2f} 个/周"}
