from io import BytesIO
import cv2
import numpy as np
from PIL import Image


def analyze_image_bytes(image_bytes, image_index=1):
    """Experimental image QA and candidate extraction; not a diagnostic model."""
    pil = Image.open(BytesIO(image_bytes)).convert("RGB")
    rgb = np.array(pil)
    height, width = rgb.shape[:2]
    scale = min(1.0, 1200 / max(width, height))
    if scale < 1:
        pil = pil.resize((max(1, int(width * scale)), max(1, int(height * scale))))
        rgb = np.array(pil)
        height, width = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    brightness = float(np.mean(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    warnings, zones = [], []
    face_detected, face_box = False, None
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(70, 70)) if not cascade.empty() else []
    if len(faces):
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        face_detected, face_box = True, [int(x), int(y), int(w), int(h)]
        regions = {
            "额头": (0.28, 0.08, 0.72, 0.32),
            "左脸颊": (0.05, 0.38, 0.42, 0.70),
            "右脸颊": (0.58, 0.38, 0.95, 0.70),
            "鼻部": (0.38, 0.34, 0.62, 0.72),
            "下巴": (0.28, 0.72, 0.72, 0.94),
        }
        for label, (x1, y1, x2, y2) in regions.items():
            crop = rgb[max(0, int(y+h*y1)):min(height, int(y+h*y2)),
                       max(0, int(x+w*x1)):min(width, int(x+w*x2))]
            if crop.size:
                r, g, b = [crop[:, :, i].astype(np.float32) for i in range(3)]
                zones.append({
                    "区域": label,
                    "实验性颜色偏差": round(float(np.mean(r-(g+b)/2)), 2),
                    "说明": "受光线、肤色、相机和妆容影响，不是临床泛红分数",
                })
        face_crop = rgb[y:y+h, x:x+w]
        hsv = cv2.cvtColor(face_crop, cv2.COLOR_RGB2HSV)
        red1 = cv2.inRange(hsv, np.array([0,55,55]), np.array([14,255,255]))
        red2 = cv2.inRange(hsv, np.array([165,55,55]), np.array([180,255,255]))
        dark = cv2.inRange(hsv, np.array([0,0,0]), np.array([180,110,100]))
        mask = cv2.bitwise_or(cv2.bitwise_or(red1, red2), dark)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        candidate_count = sum(1 for c in contours if 5 <= cv2.contourArea(c) <= max(30, (w*h)*0.002))
    else:
        candidate_count = None
        warnings.append("未检测到可靠的人脸框；建议使用正面、自然光、无遮挡照片。")
    if brightness < 65:
        warnings.append("照片偏暗，颜色分析可信度较低。")
    elif brightness > 205:
        warnings.append("照片可能过曝，颜色分析可信度较低。")
    if sharpness < 45:
        warnings.append("照片可能模糊，建议重新拍摄。")
    if width < 320 or height < 320:
        warnings.append("照片分辨率较低。")
    return {
        "image_index": image_index, "resolution": f"{width} × {height}",
        "brightness": round(brightness, 1), "sharpness": round(sharpness, 1),
        "face_detected": face_detected, "face_box": face_box, "zones": zones,
        "spot_candidate_count": candidate_count, "warnings": warnings,
        "model_note": "Classical computer-vision heuristic; not validated for acne diagnosis or lesion counting.",
    }
