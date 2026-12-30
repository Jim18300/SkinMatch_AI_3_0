import hashlib
import random
import numpy as np
import plotly.graph_objects as go

ZONE_NAMES = ["额头", "左脸颊", "右脸颊", "鼻部", "下巴"]


def simulate_sensor_readings(user_id, scan_date, photo_count=0):
    """Deterministic demo values. They are not real measurements from a physical device."""
    seed_text = f"{user_id}:{scan_date}:{photo_count}:skin-sensor-pro"
    seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:12], 16)
    rng = random.Random(seed)
    readings = {
        "hydration_pct": round(rng.uniform(39, 64), 1),
        "surface_ph": round(rng.uniform(4.8, 5.9), 2),
        "texture_index": int(rng.uniform(22, 58)),
        "sebum_index": int(rng.uniform(28, 76)),
        "temperature_c": round(rng.uniform(32.1, 34.8), 1),
        "redness_index": int(rng.uniform(12, 43)),
        "acne_candidate_count": int(rng.uniform(6, 28)),
    }
    zones = []
    for zone in ZONE_NAMES:
        zones.append({
            "面部区域": zone,
            "水分指数 (%)": round(max(15, min(85, readings["hydration_pct"] + rng.uniform(-8, 8))), 1),
            "表面 pH": round(readings["surface_ph"] + rng.uniform(-0.25, 0.25), 2),
            "纹理/凹凸指数": max(0, min(100, readings["texture_index"] + int(rng.uniform(-12, 12)))),
            "皮脂指数": max(0, min(100, readings["sebum_index"] + int(rng.uniform(-15, 15)))),
            "泛红指数": max(0, min(100, readings["redness_index"] + int(rng.uniform(-10, 10)))),
        })
    return {
        "device": "Skin Sensor Pro · conceptual spherical sensor",
        "mode": "SIMULATED DEMO DATA",
        "scan_date": str(scan_date),
        "photo_count_reference": int(photo_count),
        "readings": readings,
        "zones": zones,
        "disclaimer": "Simulated values only. No physical sensor is connected.",
    }


def make_3d_face_figure(scan):
    """Interactive conceptual facial surface; not a true 3D scan reconstruction."""
    readings = scan.get("readings", {})
    x = np.linspace(-0.9, 0.9, 90)
    y = np.linspace(-1.2, 1.2, 110)
    X, Y = np.meshgrid(x, y)
    mask = (X / 0.78) ** 2 + (Y / 1.12) ** 2 <= 1.0
    Z = 0.06 + 0.10 * np.exp(-((X / 0.42) ** 2 + ((Y + 0.08) / 0.78) ** 2))
    Z += 0.30 * np.exp(-((X / 0.14) ** 2 + ((Y + 0.05) / 0.40) ** 2))
    Z += 0.10 * np.exp(-(((np.abs(X) - 0.43) / 0.23) ** 2 + ((Y + 0.15) / 0.34) ** 2))
    Z += 0.07 * np.exp(-((X / 0.28) ** 2 + ((Y - 0.60) / 0.22) ** 2))
    Z = np.where(mask, Z, np.nan)
    base = float(readings.get("redness_index", 25))
    texture = float(readings.get("texture_index", 35))
    surface = base + 0.28 * texture * np.exp(-((X / 0.75) ** 2 + ((Y + 0.05) / 0.85) ** 2))
    surface += 8 * np.exp(-(((np.abs(X) - 0.42) / 0.20) ** 2 + ((Y + 0.1) / 0.35) ** 2))
    surface = np.where(mask, surface, np.nan)
    fig = go.Figure(data=[go.Surface(
        x=X, y=Y, z=Z, surfacecolor=surface, colorscale="RdYlBu_r",
        cmin=10, cmax=75, colorbar=dict(title="Demo signal"), opacity=0.98,
    )])
    fig.update_layout(
        title="Skin Sensor Pro · 3D facial surface concept",
        height=520, margin=dict(l=0, r=0, t=55, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        scene=dict(
            xaxis=dict(visible=False), yaxis=dict(visible=False), zaxis=dict(visible=False),
            aspectmode="manual", aspectratio=dict(x=1, y=1.25, z=0.35),
            camera=dict(eye=dict(x=1.65, y=0.1, z=0.45)), bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig
