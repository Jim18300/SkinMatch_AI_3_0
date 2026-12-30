import hashlib
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from skinmatch.analysis import (
    ACNE_PATTERN_LABELS,
    REDNESS_LABELS,
    analyze_image_bytes,
    calculate_acne_efficacy,
    calculate_tolerance,
    summarize_images,
)
from skinmatch.catalog import (
    INPUT_PRODUCTS,
    PRODUCTS,
    analyse_other_product,
    match_products,
    product_by_id,
)
from skinmatch.history import add_followup, export_followups, get_followups

ROOT = Path(__file__).parent

st.set_page_config(
    page_title="SkinMatch AI 4.1 | Personalized Acne Care",
    page_icon="🧴",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------
# L'Oréal-inspired digital beauty aesthetic (independent prototype identity)
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    :root { --ink:#080808; --muted:#6c6c6c; --line:#e5e5e5; --red:#d51f4b; --soft:#f6f6f6; }
    html, body, [class*="css"] {
      font-family: Arial, "Helvetica Neue", Helvetica, "PingFang SC", "Noto Sans SC", sans-serif;
      color:var(--ink); letter-spacing:0; }
    .stApp { background:#fff; color:var(--ink); }
    .main .block-container { max-width:1220px; padding-top:1.1rem; padding-bottom:3rem; }
    h1,h2,h3,h4 { color:#080808 !important; font-family:Arial,"Helvetica Neue",Helvetica,"PingFang SC",sans-serif !important; font-weight:750 !important; letter-spacing:-.025em !important; }
    h1 { font-size:2.55rem !important; }
    h2 { font-size:1.8rem !important; }
    h3 { font-size:1.15rem !important; }
    p,li,label { line-height:1.58; }
    .brandbar { display:flex; align-items:center; gap:15px; border-bottom:1px solid #111; padding:.3rem 0 .8rem; margin-bottom:1.1rem; }
    .wordmark { font-size:1.15rem; letter-spacing:.10em; font-weight:900; color:#050505; }
    .wordmark span { color:var(--red); }
    .brandline { width:1px; height:19px; background:#bcbcbc; }
    .branddescriptor { font-size:.66rem; letter-spacing:.18em; color:#555; font-weight:800; }
    .hero { background:#090909; color:white; padding:1.65rem 1.8rem 1.55rem; margin:0 0 1.15rem; border-radius:0; position:relative; overflow:hidden; }
    .hero:after { content:""; position:absolute; right:-55px; top:-95px; width:300px; height:300px; border:1px solid #4d4d4d; border-radius:50%; box-shadow:0 0 0 32px #171717,0 0 0 64px #111; opacity:.55; }
    .hero-kicker { font-size:.67rem; letter-spacing:.19em; color:#e4e4e4; font-weight:800; }
    .hero h1 { color:#fff !important; margin:.35rem 0 .25rem; font-size:2.65rem !important; }
    .hero-sub { color:#fff; font-size:1rem; font-weight:700; }
    .hero-cn { color:#c7c7c7; font-size:.88rem; margin-top:.25rem; }
    .hero-redline { width:72px; height:4px; background:var(--red); margin-top:1.05rem; }
    .hero-tags { display:flex; flex-wrap:wrap; gap:.45rem; margin-top:1rem; position:relative; z-index:1; }
    .hero-tag { border:1px solid #555; color:#eee; padding:.26rem .58rem; font-size:.67rem; letter-spacing:.04em; }
    .notice { border-left:3px solid var(--red); background:#f7f7f7; padding:.8rem 1rem; margin:.9rem 0 1.2rem; color:#444; font-size:.82rem; }
    .kicker { color:#777; font-size:.68rem; font-weight:850; letter-spacing:.17em; margin-bottom:-.25rem; }
    .intro { color:#656565; font-size:.91rem; margin-top:-.25rem; margin-bottom:1.1rem; }
    .section-rule { border:0; border-top:1px solid #dedede; margin:1.3rem 0; }
    .priority-tag { display:inline-block; background:var(--red); color:white; padding:.2rem .52rem; font-size:.68rem; letter-spacing:.08em; font-weight:800; }
    .analysis-title { font-size:1.4rem; font-weight:850; margin:.5rem 0 .2rem; }
    .analysis-sub { color:#666; font-size:.85rem; margin-bottom:.9rem; }
    .metric-tile { border:1px solid #e2e2e2; padding:1rem 1.05rem; min-height:120px; background:#fff; }
    .metric-label { font-size:.69rem; font-weight:800; letter-spacing:.08em; color:#555; text-transform:uppercase; }
    .metric-value { font-size:2rem; line-height:1.2; font-weight:850; color:#080808; margin:.32rem 0 .18rem; }
    .metric-note { color:#777; font-size:.76rem; }
    .bar-track { height:5px; background:#e6e6e6; margin-top:.65rem; }
    .bar-fill { height:5px; background:var(--red); }
    .routine-band { background:#090909; color:#fff; padding:.65rem 1rem; text-align:center; font-size:.72rem; letter-spacing:.18em; font-weight:800; margin:1rem 0 .8rem; }
    .product-card { display:grid; grid-template-columns:175px minmax(0,1fr); gap:1.15rem; border:1px solid #e3e3e3; padding:1rem; margin:.65rem 0; background:#fff; }
    .product-photo { min-height:185px; height:185px; position:relative; background:#fafafa; display:flex; align-items:center; justify-content:center; overflow:hidden; }
    .product-photo img { width:100%; height:100%; object-fit:contain; position:absolute; inset:0; padding:8px; }
    .product-photo-fallback { color:#999; font-size:.72rem; text-align:center; letter-spacing:.08em; font-weight:800; padding:1rem; }
    .product-brand { color:#777; font-size:.66rem; font-weight:850; letter-spacing:.17em; text-transform:uppercase; }
    .product-name { font-size:1.08rem; font-weight:850; margin:.25rem 0 .45rem; color:#090909; }
    .product-ingredient { display:inline-block; background:#f5f5f5; padding:.25rem .5rem; font-size:.73rem; font-weight:750; color:#333; }
    .product-copy { font-size:.82rem; color:#555; margin:.5rem 0; line-height:1.5; }
    .shop-button { display:inline-block; background:#050505; color:white !important; text-decoration:none !important; padding:.58rem 1.1rem; font-size:.68rem; font-weight:850; letter-spacing:.10em; margin-top:.35rem; }
    .shop-button:hover { background:var(--red); }
    .product-status { display:inline-block; color:var(--red); border:1px solid var(--red); font-size:.65rem; font-weight:800; letter-spacing:.06em; padding:.18rem .42rem; margin-bottom:.4rem; }
    .result-panel { border:1px solid #e4e4e4; padding:1.1rem; margin:.8rem 0; }
    .red-alert { border-left:4px solid var(--red); background:#fff6f8; padding:.8rem 1rem; color:#4c202c; }
    .black-band { background:#0a0a0a; color:white; padding:.7rem 1rem; font-size:.7rem; font-weight:800; letter-spacing:.14em; text-align:center; margin:1rem 0; }
    .muted { color:#777; font-size:.78rem; }
    .footer { text-align:center; color:#888; font-size:.72rem; padding:1.6rem .2rem .2rem; line-height:1.6; border-top:1px solid #e5e5e5; margin-top:2rem; }
    div[data-testid="stRadio"] > label, div[data-testid="stMultiSelect"] label { font-weight:750; }
    div[data-testid="stTabs"] button { font-weight:750; }
    div[data-testid="stButton"] button, div[data-testid="stFormSubmitButton"] button, div[data-testid="stLinkButton"] a {
      border-radius:0 !important; font-weight:800; min-height:2.65rem; letter-spacing:.02em; }
    div[data-testid="stButton"] button[kind="primary"] { background:#080808; border:1px solid #080808; color:white; }
    div[data-testid="stButton"] button[kind="primary"]:hover { background:var(--red); border-color:var(--red); }
    div[data-testid="stMetric"] { background:#fff; border:1px solid #e5e5e5; border-radius:0; padding:.8rem .9rem; }
    div[data-testid="stDataFrame"] { border:1px solid #e5e5e5; border-radius:0; overflow:hidden; }
    div[data-testid="stFileUploader"] section { border-radius:0; border:1px dashed #aaa; background:#fafafa; }
    @media(max-width:700px) {
      .main .block-container { padding-left:.85rem; padding-right:.85rem; }
      .hero { padding:1.25rem 1rem; }
      .hero h1 { font-size:2.05rem !important; }
      .product-card { grid-template-columns:1fr; }
      .product-photo { height:190px; }
      .branddescriptor { display:none; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

STEPS = [
    "1 · 用户输入 / USER INPUT",
    "2 · 图像分析 / IMAGE ANALYSIS",
    "3A · 耐受性 / TOLERANCE",
    "3B · 痤疮疗效 / ACNE EFFICACY",
    "4 · 产品匹配 / PRODUCT MATCHING",
    "5 · 持续监测 / MONITORING",
]
DURATION_OPTIONS = {
    "不确定 / Not sure": None,
    "刚开始，少于 2 周 / Just started, under 2 weeks": 1,
    "2–6 周 / 2–6 weeks": 4,
    "6–8 周 / 6–8 weeks": 7,
    "8–12 周 / 8–12 weeks": 10,
    "超过 12 周 / More than 12 weeks": 14,
}

DEFAULTS = {
    "active_step": STEPS[0],
    "input_data": None,
    "image_results": [],
    "latest_photo_result": None,
    "baseline_metrics": None,
    "tolerance_result": None,
    "efficacy_result": None,
    "match_result": None,
    "followups": [],
    "followup_hashes": [],
    "input_error": None,
    "followup_error": None,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value


def _duration_weeks():
    return DURATION_OPTIONS.get(st.session_state.get("treatment_duration", "不确定 / Not sure"))


def _make_record(result, record_date=None):
    acne = result.get("acne") or {}
    return {
        "date": record_date or str(date.today()),
        "acne_candidate_count": acne.get("acne_candidate_count"),
        "inflammatory_candidate_count": acne.get("inflammatory_candidate_count"),
        "comedone_like_candidate_count": acne.get("comedone_like_candidate_count"),
        "acne_pattern": acne.get("acne_pattern"),
        "redness_index": result.get("redness_index"),
        "redness_code": result.get("redness_code"),
        "photo_confidence": result.get("confidence"),
    }


def _build_tolerance_data(data):
    other_profile = data.get("other_profile", {})
    return {
        "stinging": data.get("stinging", False),
        "stinging_areas": data.get("stinging_areas", []),
        "active_product_count": len(data.get("current_product_ids", [])) + (1 if other_profile.get("active_classes") else 0),
        "unknown_current_product": bool(other_profile.get("unknown_active", False)),
    }


def _refresh_matching():
    data = st.session_state.input_data or {}
    latest = st.session_state.latest_photo_result or {}
    acne = latest.get("acne") or {}
    tolerance_data = _build_tolerance_data(data)
    st.session_state.tolerance_result = calculate_tolerance(tolerance_data, [latest] if latest else [])
    baseline = st.session_state.baseline_metrics
    followups = get_followups(st.session_state)
    st.session_state.efficacy_result = calculate_acne_efficacy(
        baseline, acne, followups, data.get("treatment_duration_weeks")
    )
    st.session_state.match_result = match_products(
        current_product_ids=data.get("current_product_ids", []),
        other_product_text=data.get("other_product_text", ""),
        tolerance=st.session_state.tolerance_result,
        efficacy=st.session_state.efficacy_result,
        acne_metrics=acne,
        other_profile=data.get("other_profile", {}),
    )


def start_analysis_callback():
    photo = st.session_state.get("initial_photo")
    if photo is None:
        st.session_state.input_error = "请先上传一张正面照片。 / Please upload one front-facing photo first."
        return
    if not st.session_state.get("photo_consent", False):
        st.session_state.input_error = "请先确认照片使用授权。 / Please confirm that you have the right to upload this photo."
        return

    try:
        photo_bytes = photo.getvalue()
        result = analyze_image_bytes(photo_bytes, image_index=1, angle="front")
    except Exception:
        st.session_state.input_error = "照片读取失败，请重新上传清晰的 JPG 或 PNG 图片。 / Could not read the photo. Please upload a clear JPG or PNG image."
        return

    current_ids = list(st.session_state.get("current_product_ids", []))
    other_text = st.session_state.get("other_current_product", "").strip()
    other_profile = analyse_other_product(other_text)
    duration_weeks = _duration_weeks()
    acne = result.get("acne") or None
    baseline = acne.copy() if acne else None
    record = _make_record(result)

    data = {
        "photo_bytes": photo_bytes,
        "current_product_ids": current_ids,
        "other_product_text": other_text,
        "other_profile": other_profile,
        "stinging": bool(st.session_state.get("stinging_yes", False)),
        "stinging_areas": list(st.session_state.get("stinging_areas", [])),
        "treatment_duration_weeks": duration_weeks,
        "created_at": str(date.today()),
    }
    st.session_state.input_data = data
    st.session_state.image_results = [result]
    st.session_state.latest_photo_result = result
    st.session_state.baseline_metrics = baseline
    st.session_state.followups = [record] if acne else []
    st.session_state.followup_hashes = [hashlib.sha256(photo_bytes).hexdigest()]
    st.session_state.input_error = None
    st.session_state.followup_error = None
    _refresh_matching()
    st.session_state.active_step = STEPS[1]


def save_followup_callback():
    data = st.session_state.input_data or {}
    if not data:
        st.session_state.followup_error = "请先完成首次照片分析。 / Complete the initial photo analysis first."
        return
    photo = st.session_state.get("followup_photo")
    if photo is None:
        st.session_state.followup_error = "请先上传本次追踪照片。 / Upload a follow-up photo first."
        return
    payload = photo.getvalue()
    digest = hashlib.sha256(payload).hexdigest()
    if digest in st.session_state.followup_hashes:
        st.session_state.followup_error = "这张照片已经记录过，请上传新的追踪照片。 / This photo has already been recorded. Please upload a new one."
        return
    try:
        result = analyze_image_bytes(payload, image_index=len(get_followups(st.session_state)) + 1, angle="front")
    except Exception:
        st.session_state.followup_error = "照片读取失败，请重新上传 JPG 或 PNG。 / Could not read the photo. Please upload a JPG or PNG."
        return
    if not result.get("face_detected") or not result.get("acne"):
        st.session_state.followup_error = "暂时无法识别人脸或分析痘痘候选点。请使用正面、自然光、无遮挡照片。 / Face or spot candidates could not be assessed. Use a front-facing photo in natural light without obstruction."
        return
    add_followup(st.session_state, _make_record(result))
    st.session_state.followup_hashes.append(digest)
    st.session_state.latest_photo_result = result
    st.session_state.image_results = [result]
    st.session_state.followup_error = None
    _refresh_matching()


def render_product_card(product, status, reason):
    image_url = product.get("image_url", "")
    html = f"""
    <div class="product-card">
      <div class="product-photo">
        <div class="product-photo-fallback">{product['brand']}<br>PRODUCT IMAGE</div>
        <img src="{image_url}" alt="{product['full_name']}" loading="lazy" onerror="this.style.display='none'">
      </div>
      <div>
        <div class="product-brand">{product['brand']}</div>
        <div class="product-name">{product['name']}</div>
        <span class="product-status">{status}</span><br>
        <span class="product-ingredient">{product['active_ingredients']}</span>
        <div class="product-copy">{reason}</div>
        <div class="product-copy"><b>关键成分 / Key ingredients:</b> {product['ingredient_note']}</div>
        <a class="shop-button" href="{product['url']}" target="_blank" rel="noopener noreferrer">SHOP NOW ↗</a>
      </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
    with st.expander("产品注意事项 / Product cautions"):
        st.write(product["caution"])
        st.caption("图片用于原型展示；具体版本、成分和使用方法以当地官方产品页面及包装为准。 / Images are for prototype display; verify the local product page and package for formula and directions.")


def _render_metric_tile(label, value, note, fill_pct=None):
    width = max(0, min(100, int(fill_pct or 0)))
    return f"""
    <div class="metric-tile">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
      <div class="bar-track"><div class="bar-fill" style="width:{width}%"></div></div>
    </div>
    """


# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
st.markdown(
    '<div class="brandbar"><div class="wordmark">SKINMATCH <span>AI</span></div><div class="brandline"></div><div class="branddescriptor">PERSONALIZED ACNE CARE INTELLIGENCE</div></div>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">PERSONALIZED SKINCARE · PHOTO-BASED TRACKING</div>
      <h1>SkinMatch AI 4.1</h1>
      <div class="hero-sub">Beyond Product Recommendation — Into Adaptive Acne Care.</div>
      <div class="hero-cn">从单次产品推荐，升级为痤疮疗效与皮肤耐受性的动态管理。</div>
      <div class="hero-redline"></div>
      <div class="hero-tags">
        <span class="hero-tag">TOLERANCE MONITORING · 耐受性监测</span>
        <span class="hero-tag">ACNE EFFICACY · 痤疮疗效追踪</span>
        <span class="hero-tag">ADAPTIVE MATCHING · 动态产品匹配</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="notice"><b>DEMO NOTICE · 演示说明</b><br>本项目是独立创新原型，不是欧莱雅官方系统、医疗器械或医学诊断。普通自拍只能估算可见痘痘候选点与泛红外观信号，不能确认皮损类型、药物耐药或皮肤屏障损伤。<br><span class="muted">Independent prototype, not an official L’Oréal system, medical device or diagnosis. Ordinary selfies can only estimate visible spot candidates and redness appearance; they cannot confirm lesion type, drug resistance or barrier damage.</span></div>',
    unsafe_allow_html=True,
)

st.radio("流程导航 / Workflow", STEPS, key="active_step", horizontal=True, label_visibility="collapsed")
active_step = st.session_state.active_step

# ---------------------------------------------------------------------
# STEP 1 — one selfie + the original three current acne products + Other
# ---------------------------------------------------------------------
if active_step == STEPS[0]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 1</div>', unsafe_allow_html=True)
    st.header("1. 用户输入 / User Input")
    st.markdown('<div class="intro">上传一张正面照片，选择当前使用的祛痘产品，并回答一个简单问题。 / Upload one front-facing photo, select your current acne products and answer one quick question.</div>', unsafe_allow_html=True)

    st.markdown('<div class="black-band">01 · YOUR SKIN PHOTO / 上传皮肤照片</div>', unsafe_allow_html=True)
    st.markdown("**正面自拍 / Front-facing selfie**")
    st.file_uploader(
        "上传一张自然光下的正面照片 / Upload one front-facing photo in natural light",
        type=["jpg", "jpeg", "png"], key="initial_photo",
        help="尽量无滤镜、无遮挡、面部正对镜头；后续追踪尽量保持相同光线和距离。 / No filters or obstruction; face the camera. Keep lighting and distance similar for follow-ups.",
    )

    st.markdown('<div class="black-band">02 · CURRENT ACNE PRODUCTS / 当前使用的祛痘产品</div>', unsafe_allow_html=True)
    st.markdown("**你目前正在使用以下哪些产品？可多选。 / Which of these products are you currently using? Select one or more.**")
    st.multiselect(
        "当前产品 / Current products",
        options=[p["id"] for p in INPUT_PRODUCTS],
        format_func=lambda pid: next((p["name"] + " — " + p["ingredient_note"] for p in INPUT_PRODUCTS if p["id"] == pid), pid),
        key="current_product_ids", label_visibility="collapsed",
        placeholder="选择一款或多款 / Select one or more",
    )
    st.checkbox("其他产品 / Other product", key="other_product_toggle")
    if st.session_state.get("other_product_toggle"):
        st.text_input(
            "请填写其他产品名称和已知成分 / Enter the other product name and known active ingredients",
            key="other_current_product",
            placeholder="例如：Brand X 2% salicylic acid serum / 例如：某品牌过氧化苯甲酰凝胶",
        )
        st.caption("系统会尝试识别常见活性成分；若无法识别，会先提示核对成分，不会自动增加新的祛痘活性产品。 / The system checks for common actives; if unclear, it asks you to verify ingredients and will not automatically add another active.")
    else:
        st.session_state.other_current_product = ""

    with st.expander("可选：当前产品已连续使用多久？ / Optional: How long have you used the current product consistently?"):
        st.selectbox("使用时长 / Duration", list(DURATION_OPTIONS.keys()), key="treatment_duration", index=0)
        st.caption("该信息用于区分‘尚未到评估时间’与‘足够观察期内改善不明显’，不是判断耐药的依据。 / This helps distinguish an early review from limited improvement over time; it does not diagnose resistance.")

    st.markdown('<div class="black-band">03 · SKIN COMFORT / 皮肤感受</div>', unsafe_allow_html=True)
    st.markdown("**使用这些产品时，你是否有明显刺痛感？ / Do you experience noticeable stinging when using these products?**")
    st.radio("刺痛感 / Stinging", ["没有 / No", "有 / Yes"], key="stinging_choice", horizontal=True, label_visibility="collapsed")
    st.session_state.stinging_yes = st.session_state.get("stinging_choice", "没有 / No") == "有 / Yes"
    if st.session_state.stinging_yes:
        st.multiselect(
            "刺痛主要出现在哪些部位？ / Where do you feel stinging?",
            ["额头 / Forehead", "左脸颊 / Left cheek", "右脸颊 / Right cheek", "鼻部 / Nose", "下巴 / Chin"],
            key="stinging_areas", placeholder="可选 / Optional",
        )

    st.checkbox(
        "我确认有权上传这张照片，并理解本工具仅供演示，不构成医学诊断。 / I confirm I have the right to upload this photo and understand this is a demo, not a medical diagnosis.",
        key="photo_consent",
    )
    if st.session_state.input_error:
        st.error(st.session_state.input_error)
    st.button("开始分析 / START ANALYSIS", type="primary", use_container_width=True, on_click=start_analysis_callback)

# ---------------------------------------------------------------------
# STEP 2 — image analysis
# ---------------------------------------------------------------------
elif active_step == STEPS[1]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 2</div>', unsafe_allow_html=True)
    st.header("2. 图像分析 / Image Analysis")
    st.markdown('<div class="intro">从照片中提取可见痘痘候选点、分布区域与泛红指数，为 3A 和 3B 分别提供依据。 / The photo is screened for visible spot candidates, facial distribution and redness index to support 3A and 3B separately.</div>', unsafe_allow_html=True)
    result = st.session_state.latest_photo_result
    if not result:
        st.info("请先完成第一步。 / Please complete Step 1 first.")
    elif not result.get("face_detected"):
        st.warning("暂时无法稳定识别人脸。请返回第一步，使用自然光、无遮挡的正面照片。 / Face not reliably detected. Return to Step 1 and use a front-facing photo in natural light.")
        for warning in result.get("warnings", []):
            st.caption(warning)
    else:
        acne = result.get("acne") or {}
        st.markdown('<span class="priority-tag">PRIORITY CONCERN · ACNE</span>', unsafe_allow_html=True)
        st.markdown('<div class="analysis-title">My Analysis · 我的皮肤分析</div>', unsafe_allow_html=True)
        st.markdown('<div class="analysis-sub">基于当前照片的痤疮外观初筛。候选点不是医生确认的皮损计数。 / Photo-based acne appearance screening. Candidate spots are not clinician-confirmed lesion counts.</div>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(_render_metric_tile("VISIBLE SPOT CANDIDATES", acne.get("acne_candidate_count", "—"), "可见痘痘候选点 / Visible spots", min(100, acne.get("acne_candidate_count", 0) * 4)), unsafe_allow_html=True)
        with c2:
            st.markdown(_render_metric_tile("RED SPOT CANDIDATES", acne.get("inflammatory_candidate_count", "—"), "红色痘痘候选点 / Red spots", min(100, acne.get("inflammatory_candidate_count", 0) * 7)), unsafe_allow_html=True)
        with c3:
            st.markdown(_render_metric_tile("DARK SPOT CANDIDATES", acne.get("comedone_like_candidate_count", "—"), "深色小点候选 / Dark spots", min(100, acne.get("comedone_like_candidate_count", 0) * 7)), unsafe_allow_html=True)
        with c4:
            affected = sum(1 for v in acne.get("acne_zone_counts", {}).values() if v > 0)
            st.markdown(_render_metric_tile("AREAS WITH SPOTS", affected, "涉及面部区域 / Facial areas", affected * 20), unsafe_allow_html=True)

        st.markdown("**痘痘外观分布 / Visible spot pattern**")
        st.write(acne.get("acne_pattern_label", ACNE_PATTERN_LABELS["UNKNOWN"]))
        if acne.get("zone_counts_public"):
            st.dataframe(pd.DataFrame([{"区域 / Area": k, "候选点数量 / Candidate count": v} for k, v in acne["zone_counts_public"].items()]), use_container_width=True, hide_index=True)
        st.divider()
        st.markdown("**耐受性相关：泛红指数 / Tolerance-related: Redness Index**")
        r1, r2 = st.columns(2)
        r1.metric("泛红指数 / Redness Index", f"{result['redness_index']:.1f} / 100" if result.get("redness_index") is not None else "暂无法评估 / N/A")
        r2.metric("泛红类型 / Redness Pattern", result.get("redness_class", REDNESS_LABELS["UNKNOWN"]))
        for warning in result.get("warnings", []):
            st.caption("⚠️ " + warning)
        st.caption("图像算法使用传统计算机视觉规则，并非经过临床验证的痤疮识别模型；光线、肤色、相机、妆容和清晰度均可能影响结果。 / Classical computer-vision heuristics are used, not a clinically validated acne model. Lighting, skin tone, camera, makeup and sharpness can affect results.")

# ---------------------------------------------------------------------
# STEP 3A — tolerance
# ---------------------------------------------------------------------
elif active_step == STEPS[2]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 3A</div>', unsafe_allow_html=True)
    st.header("3A. 耐受性分析 / Tolerance Monitoring")
    st.markdown('<div class="intro">分析泛红指数、用户原始刺痛反馈及当前活性产品暴露；本步骤不判断祛痘疗效。 / Uses redness index, the original stinging response and current active-product exposure; this step does not measure acne efficacy.</div>', unsafe_allow_html=True)
    result = st.session_state.tolerance_result
    if not result:
        st.info("请先完成第一步照片分析。 / Complete the initial photo analysis first.")
    else:
        level_map = {
            "LOW": ("暂未发现明显刺激信号 / No major irritation signal", "success"),
            "MONITOR": ("建议持续观察 / Monitor closely", "warning"),
            "HIGH": ("较高关注 / Higher concern", "error"),
            "URGENT": ("需要及时医疗评估 / Prompt medical assessment", "error"),
            "INSUFFICIENT": ("照片信息不足 / Insufficient photo information", "info"),
        }
        label, kind = level_map.get(result["level"], level_map["INSUFFICIENT"])
        if kind == "success": st.success(label)
        elif kind == "warning": st.warning(label)
        elif kind == "error": st.error(label)
        else: st.info(label)
        c1, c2 = st.columns(2)
        c1.metric("泛红指数 / Redness Index", f"{result['redness_index']:.1f} / 100" if result.get("redness_index") is not None else "暂无法评估 / N/A")
        c2.metric("当前活性产品数量 / Active products recorded", result.get("active_product_count", 0))
        st.markdown("**分析依据 / Analysis rationale**")
        for factor in result.get("factors", []):
            st.write("• " + factor)
        st.markdown("**建议 / Suggested next steps**")
        for action in result.get("actions", []):
            st.write("• " + action)
        st.caption("普通自拍不能可靠确认干燥、脱屑、过敏或屏障损伤；如出现明显肿胀、水疱、剧烈疼痛或呼吸困难，请及时寻求医疗帮助。 / A selfie cannot reliably confirm dryness, peeling, allergy or barrier damage. Seek medical help for marked swelling, blisters, severe pain or breathing difficulty.")

# ---------------------------------------------------------------------
# STEP 3B — acne treatment efficacy, not redness
# ---------------------------------------------------------------------
elif active_step == STEPS[3]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 3B</div>', unsafe_allow_html=True)
    st.header("3B. 痤疮疗效追踪 / Acne Treatment Efficacy")
    st.markdown('<div class="intro">专门追踪可见痘痘候选点数量及其变化，不使用泛红指数代替祛痘疗效。 / Tracks visible acne-spot candidates and their changes; redness is not used as a substitute for acne efficacy.</div>', unsafe_allow_html=True)
    efficacy = st.session_state.efficacy_result
    baseline = st.session_state.baseline_metrics
    latest = (st.session_state.latest_photo_result or {}).get("acne") or {}
    if not baseline:
        st.info("初始照片无法稳定分析痘痘候选点，请重新拍摄。 / The baseline photo could not reliably assess visible spot candidates. Please retake it.")
    elif efficacy:
        st.markdown('<span class="priority-tag">ACNE EFFICACY · 痤疮疗效</span>', unsafe_allow_html=True)
        st.markdown('<div class="analysis-title">Treatment Progress · 治疗进展</div>', unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        m1.metric("初始候选点 / Baseline spots", baseline.get("acne_candidate_count", "—"))
        m2.metric("最新候选点 / Latest spots", latest.get("acne_candidate_count", "—"))
        m3.metric("疗效趋势 / Efficacy trend", efficacy.get("change_label", "—"))
        a, b = st.columns(2)
        a.metric("候选点变化 / Spot-count change", efficacy.get("improvement_label", "—"))
        b.metric("变化速度 / Change rate", efficacy.get("speed_label", "—"))
        st.markdown('<div class="result-panel">', unsafe_allow_html=True)
        st.markdown("**平台期观察 / Plateau observation**")
        st.write(efficacy.get("plateau_label", "数据不足 / Insufficient data"))
        st.markdown("</div>", unsafe_allow_html=True)
        for reason in efficacy.get("reasons", []):
            st.write("• " + reason)
        history = get_followups(st.session_state)
        if len(history) >= 2:
            chart_df = pd.DataFrame(history)
            chart_df = chart_df[["date", "acne_candidate_count"]].dropna()
            if not chart_df.empty:
                chart_df = chart_df.rename(columns={"date": "日期 / Date", "acne_candidate_count": "可见痘痘候选点 / Visible spot candidates"})
                st.line_chart(chart_df.set_index("日期 / Date"))
        st.caption("本指标用于同一用户、相近拍摄条件下的趋势演示。普通照片不能准确区分丘疹、脓疱、黑头、白头等医学皮损，也不能证明药物耐药。 / This is a same-user trend demo under similar photo conditions. Ordinary photos cannot reliably distinguish papules, pustules, blackheads or whiteheads, and cannot prove drug resistance.")

# ---------------------------------------------------------------------
# STEP 4 — only recommend from the designated five products
# ---------------------------------------------------------------------
elif active_step == STEPS[4]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 4</div>', unsafe_allow_html=True)
    st.header("4. 个性化产品匹配 / Product Matching")
    st.markdown('<div class="intro">结合 3A 耐受性与 3B 痤疮疗效，决定维持当前方案、等待更多数据，或提供一个替代候选。所有推荐只来自指定的五款产品。 / Combines 3A tolerability and 3B acne efficacy to maintain, wait for more data or suggest one alternative. Recommendations come only from the five designated products.</div>', unsafe_allow_html=True)
    result = st.session_state.match_result or {}
    data = st.session_state.input_data or {}
    if not result:
        st.info("请先完成第一步分析。 / Complete the initial analysis first.")
    else:
        if result.get("safety_message"):
            st.markdown(f'<div class="red-alert">{result["safety_message"]}</div>', unsafe_allow_html=True)
        elif result.get("rationale"):
            st.info(result["rationale"])
        current_ids = result.get("current_product_ids", [])
        if current_ids:
            st.markdown('<div class="routine-band">CURRENT ROUTINE · 当前使用产品</div>', unsafe_allow_html=True)
            for pid in current_ids:
                p = product_by_id(pid)
                if p:
                    render_product_card(p, "CURRENTLY USING · 当前使用", "第一步记录的当前产品，将用于后续照片追踪。 / Recorded as a current product for follow-up tracking.")
        if data.get("other_product_text"):
            st.caption("其他当前产品（仅作为输入分析，不会被推荐） / Other current product (input context only; never recommended): " + data["other_product_text"])
            detected = data.get("other_profile", {}).get("detected_ingredients", [])
            st.caption("识别到的成分类别 / Ingredient clues detected: " + (", ".join(detected) if detected else "尚未识别 / Not identified"))

        recommendation_id = result.get("recommendation_id")
        if recommendation_id:
            p = product_by_id(recommendation_id)
            if p:
                if result.get("recommendation_type") == "ADD_ON_REVIEW":
                    status = "POTENTIAL ADD-ON · 增加步骤候选"
                elif result.get("recommendation_type") == "SWITCH_REVIEW":
                    status = "POTENTIAL ALTERNATIVE · 替代候选"
                else:
                    status = "PERSONALIZED OPTION · 个性化候选"
                st.markdown('<div class="routine-band">NEXT STEP · 下一步产品候选</div>', unsafe_allow_html=True)
                render_product_card(p, status, result.get("rationale", "根据当前分析结果筛选。 / Selected based on the current analysis."))
        elif not current_ids and not result.get("safety_message"):
            st.info("目前没有足够信息安全地筛选新的活性产品。请先补充后续照片，再重新评估。 / There is not enough information to safely select a new active product. Add follow-up photos and reassess.")

        if result.get("recommendation_type") == "SWITCH_REVIEW":
            st.warning("这里提供的是‘更换方向’，不是自行叠加。不要自行增加用量；应核对当地产品说明，并在需要时咨询皮肤科专业人员。 / This is a possible switch direction, not an instruction to layer products. Do not increase dosage; check local labeling and consult a dermatologist when needed.")
        elif result.get("recommendation_type") == "ADD_ON_REVIEW":
            st.warning("这里提供的是‘可能增加一个治疗步骤’的讨论候选，不是自动联合用药指令。请先评估耐受性，并核对当地产品说明或咨询皮肤科专业人员。 / This is a discussion candidate for a possible additional treatment step, not an automatic combination instruction. Review tolerability and local labeling or consult a dermatologist first.")
        elif result.get("recommendation_type") == "MAINTAIN":
            st.success("当前照片趋势支持先维持并继续追踪，不需要仅因短期波动就增加活性产品。 / Current photo trends support maintaining and tracking rather than adding another active because of short-term variation.")

        st.divider()
        st.markdown("**五款指定产品目录 / Five-product recommendation catalogue**")
        st.caption("所有可推荐产品均限制在以下目录中；‘Other’填写的产品只用于分析，不会进入推荐结果。 / All recommendations are restricted to this catalogue. Products entered under Other are analysis inputs only.")
        cols = st.columns(5)
        for col, p in zip(cols, PRODUCTS):
            with col:
                st.markdown(f"<div style='text-align:center;border:1px solid #e6e6e6;padding:.55rem;min-height:92px'><div style='font-size:.62rem;color:#777;letter-spacing:.1em;font-weight:800'>{p['brand']}</div><div style='font-size:.78rem;font-weight:800;margin-top:.35rem'>{p['name']}</div><div style='font-size:.65rem;color:#666;margin-top:.3rem'>{p['active_ingredients']}</div></div>", unsafe_allow_html=True)
        st.caption("产品信息和配方可能因国家/地区而不同；请以当地官方页面及产品包装为准。 / Product availability and formulas vary by market; check local official pages and packaging.")

# ---------------------------------------------------------------------
# STEP 5 — photo-only follow-up monitoring; no repeated subjective form
# ---------------------------------------------------------------------
elif active_step == STEPS[5]:
    st.markdown('<div class="kicker">SKINMATCH AI · STEP 5</div>', unsafe_allow_html=True)
    st.header("5. 持续监测 / Continuous Monitoring")
    st.markdown('<div class="intro">不再要求用户重复填写主观问卷。只需上传下一张正面照片，系统结合首次提供的产品和刺痛信息，自动更新耐受性与痤疮疗效分析。 / No repeated subjective questionnaire. Upload another front-facing photo; the system reuses the original product and stinging information to update tolerance and acne efficacy.</div>', unsafe_allow_html=True)
    if not st.session_state.input_data:
        st.info("请先完成第一步，建立初始照片基线。 / Complete Step 1 to establish a baseline.")
    else:
        st.markdown('<div class="black-band">PHOTO FOLLOW-UP · 照片追踪</div>', unsafe_allow_html=True)
        st.markdown("**请尽量保持相同光线、距离、角度和拍摄设备。 / Keep lighting, distance, angle and camera as consistent as possible.**")
        st.file_uploader("上传本次追踪照片 / Upload a follow-up selfie", type=["jpg", "jpeg", "png"], key="followup_photo")
        st.button("分析照片并更新趋势 / ANALYZE & UPDATE", type="primary", use_container_width=True, on_click=save_followup_callback)
        if st.session_state.followup_error:
            st.error(st.session_state.followup_error)

        history = get_followups(st.session_state)
        if history:
            st.markdown('<div class="routine-band">YOUR ACNE PROGRESS · 痤疮变化趋势</div>', unsafe_allow_html=True)
            hist_df = pd.DataFrame(history)
            chart_df = hist_df[["date", "acne_candidate_count"]].dropna() if "acne_candidate_count" in hist_df.columns else pd.DataFrame()
            if not chart_df.empty:
                chart_df = chart_df.rename(columns={"date": "日期 / Date", "acne_candidate_count": "可见痘痘候选点 / Visible spot candidates"})
                st.line_chart(chart_df.set_index("日期 / Date"))
            display_cols = [c for c in ["date", "acne_candidate_count", "inflammatory_candidate_count", "comedone_like_candidate_count", "redness_index"] if c in hist_df.columns]
            display_names = {
                "date": "日期 / Date", "acne_candidate_count": "痘痘候选点 / Spot candidates",
                "inflammatory_candidate_count": "红色候选点 / Red candidates",
                "comedone_like_candidate_count": "深色候选点 / Dark candidates",
                "redness_index": "泛红指数 / Redness index (3A)",
            }
            st.dataframe(hist_df[display_cols].rename(columns=display_names), use_container_width=True, hide_index=True)
            st.download_button("导出追踪记录 / EXPORT HISTORY", data=export_followups(history), file_name="skinmatch_acne_tracking.csv", mime="text/csv")
        else:
            st.info("当前还没有可比较的痤疮基线。 / No comparable acne baseline is available yet.")

        st.divider()
        st.markdown("**最新分析摘要 / Latest analysis summary**")
        latest = st.session_state.latest_photo_result or {}
        acne = latest.get("acne") or {}
        if acne:
            a, b, c = st.columns(3)
            a.metric("痘痘候选点 / Spot candidates", acne.get("acne_candidate_count", "—"))
            b.metric("红色候选点 / Red candidates", acne.get("inflammatory_candidate_count", "—"))
            c.metric("耐受风险 / Tolerance", (st.session_state.tolerance_result or {}).get("level", "—"))
        st.caption("后续分析沿用首次提供的产品和刺痛反馈，不要求用户每次重新填写。若更换产品，需重新建立当前产品记录。 / Follow-ups reuse the original product and stinging inputs. If the user changes products, update the current-product record in a new session.")

# ---------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------
st.markdown(
    """
    <div class="footer">
      <b>SKINMATCH AI 4.1</b> · INDEPENDENT BILINGUAL INNOVATION PROTOTYPE<br>
      Inspired by premium beauty digital experiences; not affiliated with or endorsed by L’Oréal.<br>
      普通自拍图像分析仅用于原型演示，不构成医学诊断、处方或耐药性判断。产品配方请以当地官方页面和包装为准。
    </div>
    """,
    unsafe_allow_html=True,
)
