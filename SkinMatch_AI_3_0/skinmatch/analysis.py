from io import BytesIO

import cv2
import numpy as np
from PIL import Image


def _brightness_label(value):
    if value < 65:
        return "偏暗"
    if value > 205:
        return "偏亮"
    return "适中"


def _sharpness_label(value):
    if value < 45:
        return "可能模糊"
    if value < 110:
        return "一般"
    return "较清晰"


def facial_zone_labels():
    return ["额头", "左脸颊", "右脸颊", "鼻部", "下巴"]


def analyze_image_bytes(image_bytes, image_index=1):
    """Basic image QA and experimental colour statistics, not a diagnostic model."""
    pil = Image.open(BytesIO(image_bytes)).convert("RGB")
    rgb = np.array(pil)
    height, width = rgb.shape[:2]

    # Limit image size for predictable memory use.
    scale = min(1.0, 1200 / max(width, height))
    if scale < 1:
        new_size = (max(1, int(width * scale)), max(1, int(height * scale)))
        pil = pil.resize(new_size)
        rgb = np.array(pil)
        height, width = rgb.shape[:2]

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    brightness = float(np.mean(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    face_detected = False
    zones = []
    warnings = []

    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    detector = cv2.CascadeClassifier(cascade_path)
    faces = detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(70, 70),
    ) if not detector.empty() else []

    if len(faces) > 0:
        # Use the largest detected face.
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        face_detected = True
        # Approximate regions inside the face bounding box. These are not anatomical landmarks.
        regions = {
            "额头": (0.28, 0.08, 0.72, 0.32),
            "左脸颊": (0.05, 0.38, 0.42, 0.70),
            "右脸颊": (0.58, 0.38, 0.95, 0.70),
            "鼻部": (0.38, 0.34, 0.62, 0.72),
            "下巴": (0.28, 0.72, 0.72, 0.94),
        }
        for label, (x1, y1, x2, y2) in regions.items():
            ax1 = max(0, int(x + w * x1))
            ay1 = max(0, int(y + h * y1))
            ax2 = min(width, int(x + w * x2))
            ay2 = min(height, int(y + h * y2))
            crop = rgb[ay1:ay2, ax1:ax2]
            if crop.size == 0:
                continue
            # A simple red-channel excess proxy. Highly affected by lighting, camera, skin tone and makeup.
            r = crop[:, :, 0].astype(np.float32)
            g = crop[:, :, 1].astype(np.float32)
            b = crop[:, :, 2].astype(np.float32)
            red_excess = float(np.mean(r - (g + b) / 2.0))
            zones.append({
                "面部区域": label,
                "实验性红色通道偏差": round(red_excess, 2),
                "说明": "仅为图像颜色特征，不代表临床泛红程度",
            })
    else:
        warnings.append("未检测到可靠的人脸框；请使用正面、无遮挡、自然光照片。")

    if brightness < 65:
        warnings.append("照片偏暗，颜色分析可信度较低。")
    elif brightness > 205:
        warnings.append("照片可能过曝，颜色分析可信度较低。")
    if sharpness < 45:
        warnings.append("照片可能模糊，建议重新拍摄。")
    if width < 320 or height < 320:
        warnings.append("照片分辨率较低。")

    return {
        "image_index": image_index,
        "resolution": f"{width} × {height}",
        "brightness": round(brightness, 1),
        "brightness_label": _brightness_label(brightness),
        "sharpness": round(sharpness, 1),
        "sharpness_label": _sharpness_label(sharpness),
        "face_detected": face_detected,
        "zones": zones,
        "warnings": warnings,
    }


def calculate_tolerance(data):
    redness = int(data.get("redness", 0))
    dryness = int(data.get("dryness", 0))
    stinging = int(data.get("stinging", 0))
    peeling = int(data.get("peeling", 0))

    # Transparent demonstration score only; not a validated clinical scale.
    score = redness + dryness + (stinging * 2) + peeling
    urgent = any([
        data.get("breathing_issue", False),
        data.get("severe_swelling", False),
        data.get("blistering", False),
        data.get("severe_pain", False),
    ])

    if urgent:
        level = "URGENT REVIEW"
    elif score >= 9:
        level = "HIGH"
    elif score >= 4:
        level = "MODERATE"
    else:
        level = "LOW"

    location = data.get("redness_location", "不确定")
    if location == "痘痘/皮损周围":
        redness_class = "R1 · 痤疮/皮损周围泛红（用户反馈）"
    elif location == "没有明显痘痘的区域":
        redness_class = "R2 · 非皮损区域泛红（用户反馈）"
    elif location == "两者都有":
        redness_class = "R1 + R2 · 两类区域均有泛红（用户反馈）"
    else:
        redness_class = "未分类 · 需要进一步确认"

    reasons = [
        f"泛红 {redness}/3，干燥 {dryness}/3，刺痛 {stinging}/3，脱皮 {peeling}/3。",
        f"泛红位置：{redness_class}。",
        f"与产品使用的时间关系：{data.get('onset', '未填写')}。",
        f"近期症状趋势：{data.get('symptom_trend', '未填写')}。",
    ]
    if data.get("current_products"):
        reasons.append("当前产品暴露记录：" + "、".join(data["current_products"]) + "。")
    else:
        reasons.append("尚未记录当前使用产品，无法建立产品暴露关联。")

    if urgent:
        actions = [
            "暂不进行自动产品加购或活性成分叠加。",
            "尽快寻求医疗专业人员评估；呼吸困难或喉咙紧缩等情况应立即联系急救服务。",
            "不要依靠自拍或本评分自行判断过敏、感染或屏障损伤。",
        ]
    elif level == "HIGH":
        actions = [
            "暂停新增活性成分和自行叠加产品；对正在使用的可疑产品，按说明及专业意见处理。",
            "若症状明显、持续或加重，联系皮肤科/医疗专业人员。",
            "在症状得到评估前，产品匹配优先显示温和清洁与基础保湿候选，不自动推荐新的祛痘活性产品。",
        ]
    elif level == "MODERATE":
        actions = [
            "先检查产品使用频率、叠加成分和近期新增产品，不要自动增加用量。",
            "暂缓同时引入多个新的活性产品；关注症状是否持续或加重。",
            "可查看温和清洁和基础保湿候选；如不适持续，寻求专业意见。",
        ]
    else:
        actions = [
            "目前问卷未显示明显高风险信号，但不能据此证明产品一定适合。",
            "按照产品标签和专业建议使用，逐一引入新产品并继续记录变化。",
            "如出现持续刺激、明显肿胀或症状恶化，重新评估并寻求专业意见。",
        ]

    return {
        "score": float(score),
        "level": level,
        "urgent": urgent,
        "redness_class": redness_class,
        "onset": data.get("onset", "未填写"),
        "symptom_trend": data.get("symptom_trend", "未填写"),
        "reasons": reasons,
        "actions": actions,
    }


def detect_plateau(followups):
    """Require at least three time-ordered records; detect two small consecutive changes."""
    if len(followups) < 3:
        return None
    rows = sorted(followups, key=lambda r: r.get("date", ""))
    last = rows[-3:]
    counts = [int(r.get("lesion_count", 0)) for r in last]
    improvements = [counts[0] - counts[1], counts[1] - counts[2]]
    # A plateau means little improvement across both intervals, not worsening.
    if all(0 <= change <= 1 for change in improvements):
        return True
    return False


def calculate_efficacy(baseline, current, weeks, followups=None):
    followups = followups or []
    baseline = int(baseline)
    current = int(current)
    weeks = float(weeks)

    if baseline <= 0:
        improvement = None
        improvement_label = "缺少基准值"
        speed_label = "缺少基准值"
        reasons = ["开始治疗时的皮损数量为 0 或未录入，暂时无法计算改善率。"]
    else:
        improvement = (baseline - current) / baseline * 100.0
        improvement_label = f"{improvement:.1f}%"
        if weeks > 0:
            speed = (baseline - current) / weeks
            speed_label = f"{speed:.2f} 个/周"
        else:
            speed_label = "需要填写使用周数"
        reasons = [
            f"基准皮损数量：{baseline}；当前皮损数量：{current}。",
            f"已记录使用时间：{weeks:g} 周。",
            "数量由用户确认录入，当前不是自动图像计数。",
        ]

    plateau = detect_plateau(followups)
    if plateau is True:
        plateau_label = "可能出现平台期"
        reasons.append("最近三次随访中的连续数量变化较小；这只是平台期提示，不代表耐药。")
    elif plateau is False:
        plateau_label = "尚无明显平台期信号"
    else:
        plateau_label = "数据不足"
        reasons.append("至少需要三次按时间记录的随访，才能进行初步平台期筛查。")

    actions = [
        "先核对使用依从性、产品使用时间、使用方式和是否有新产品加入。",
        "不要仅凭改善变慢就自动增加用量、叠加活性成分或认定产生耐药性。",
        "若持续无改善、明显恶化或出现疼痛性/广泛皮损，考虑专业评估。",
    ]
    return {
        "improvement": improvement,
        "improvement_label": improvement_label,
        "speed_label": speed_label,
        "plateau_label": plateau_label,
        "reasons": reasons,
        "actions": actions,
    }
