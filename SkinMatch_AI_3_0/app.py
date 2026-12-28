import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from skinmatch.analysis import (
    analyze_image_bytes,
    calculate_efficacy,
    calculate_tolerance,
)
from skinmatch.catalog import PRODUCTS, match_products, product_by_id
from skinmatch.history import add_followup, export_followups, get_followups

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"

st.set_page_config(
    page_title="SkinMatch AI | 皮肤耐受性与疗效管理",
    page_icon="🧴",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# Design system — refined bilingual typography and visual hierarchy
# ---------------------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
      --sm-ink: #172b4d;
      --sm-muted: #65758b;
      --sm-blue: #315f91;
      --sm-blue-soft: #edf4fb;
      --sm-green: #39765b;
      --sm-green-soft: #edf6f1;
      --sm-purple: #78549b;
      --sm-purple-soft: #f4eff9;
      --sm-amber: #a66a25;
      --sm-amber-soft: #fff5e9;
      --sm-line: #e4eaf1;
      --sm-card: #ffffff;
    }
    html, body, [class*="css"] {
      font-family: Inter, "SF Pro Display", "SF Pro Text", "PingFang SC",
                   "Noto Sans CJK SC", "Microsoft YaHei", Arial, sans-serif;
      letter-spacing: .005em;
    }
    .stApp {
      background:
        radial-gradient(circle at 4% 0%, rgba(218,235,249,.40), transparent 28%),
        radial-gradient(circle at 98% 6%, rgba(224,241,231,.42), transparent 25%),
        #fbfcfe;
      color: var(--sm-ink);
    }
    .main .block-container {
      max-width: 1260px;
      padding-top: 1.45rem;
      padding-bottom: 3rem;
    }
    h1, h2, h3, h4 {
      color: var(--sm-ink);
      letter-spacing: -.025em;
      font-weight: 750 !important;
    }
    h1 { font-size: 2.45rem !important; }
    h2 { font-size: 1.65rem !important; }
    h3 { font-size: 1.22rem !important; }
    p, li, label, .stMarkdown {
      line-height: 1.62;
    }
    .hero {
      position: relative;
      overflow: hidden;
      padding: 1.75rem 1.9rem;
      border: 1px solid rgba(255,255,255,.85);
      border-radius: 24px;
      background: linear-gradient(112deg, #eaf2fb 0%, #f1f5fb 48%, #edf6f0 100%);
      box-shadow: 0 12px 36px rgba(37, 67, 103, .07);
      margin-bottom: .75rem;
    }
    .hero:after {
      content: "";
      position: absolute;
      width: 230px; height: 230px;
      right: -70px; top: -115px;
      border-radius: 50%;
      background: rgba(255,255,255,.42);
    }
    .hero-kicker {
      position: relative; z-index: 1;
      color: #4e6d8f;
      font-size: .74rem; font-weight: 800;
      letter-spacing: .16em; text-transform: uppercase;
      margin-bottom: .6rem;
    }
    .hero h1 {
      position: relative; z-index: 1;
      margin: 0; color: #183c64;
      font-size: 2.55rem !important;
      line-height: 1.12;
    }
    .hero-sub {
      position: relative; z-index: 1;
      color: #476581; margin-top: .65rem;
      font-size: 1.02rem; font-weight: 550;
    }
    .hero-cn {
      position: relative; z-index: 1;
      color: #657b90; margin-top: .2rem;
      font-size: .92rem;
    }
    .hero-pills {
      position: relative; z-index: 1;
      display: flex; flex-wrap: wrap; gap: .48rem;
      margin-top: 1rem;
    }
    .hero-pill {
      border: 1px solid rgba(65,101,137,.15);
      background: rgba(255,255,255,.58);
      color: #42617f; border-radius: 999px;
      padding: .28rem .68rem; font-size: .75rem; font-weight: 650;
    }
    .notice {
      border: 1px solid #e5eaf0; border-radius: 13px;
      background: rgba(255,255,255,.82);
      padding: .8rem 1rem; color: #5c6d80;
      font-size: .86rem; line-height: 1.55;
      margin: .7rem 0 1rem 0;
    }
    .section-kicker {
      color: #71849a; font-size: .73rem; font-weight: 800;
      letter-spacing: .12em; text-transform: uppercase;
      margin-bottom: -.3rem;
    }
    .step-intro {
      color: #5e7188; font-size: .96rem;
      margin-top: -.2rem; margin-bottom: 1rem;
    }
    .soft-card {
      border: 1px solid var(--sm-line);
      border-radius: 17px; background: var(--sm-card);
      padding: 1.05rem 1.15rem;
      box-shadow: 0 5px 18px rgba(31,55,82,.035);
      margin: .45rem 0;
    }
    .paid-card {
      border: 1px solid #ecd6b2;
      border-radius: 17px;
      background: linear-gradient(135deg, #fffaf2, #fff5e8);
      padding: 1.1rem 1.2rem;
      margin: .55rem 0 1rem 0;
    }
    .paid-label {
      display: inline-block; padding: .2rem .58rem;
      border-radius: 999px; background: #f5e3c8;
      color: #8b5a1f; font-size: .72rem; font-weight: 800;
      letter-spacing: .04em;
    }
    .mini-en {
      color: #7a8a9d; font-size: .78rem; font-weight: 500;
      margin-top: -.15rem;
    }
    .product-card {
      border: 1px solid #e3e9f0; border-radius: 16px;
      background: white; padding: 1rem 1.1rem;
      box-shadow: 0 5px 16px rgba(31,55,82,.035);
      margin: .55rem 0;
    }
    .product-tag {
      display: inline-block; border-radius: 999px;
      background: #eef3f8; color: #4b6682;
      font-size: .72rem; font-weight: 750;
      padding: .18rem .58rem; margin-bottom: .45rem;
    }
    .risk-card {
      border-radius: 16px; padding: 1rem 1.1rem;
      border: 1px solid #e3e9f0; background: white;
    }
    div[data-testid="stTabs"] button {
      font-weight: 680;
      font-size: .88rem;
      padding-top: .7rem; padding-bottom: .7rem;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
      color: #285d91;
    }
    div[data-testid="stButton"] button,
    div[data-testid="stFormSubmitButton"] button {
      border-radius: 11px;
      font-weight: 700;
      min-height: 2.65rem;
      transition: all .18s ease;
    }
    div[data-testid="stButton"] button[kind="primary"],
    div[data-testid="stFormSubmitButton"] button[kind="primary"] {
      background: linear-gradient(100deg, #315f91, #477e9d);
      border: 0;
    }
    div[data-testid="stExpander"] {
      border: 1px solid #e5eaf0;
      border-radius: 13px;
      background: rgba(255,255,255,.72);
    }
    div[data-testid="stMetric"] {
      background: white; border: 1px solid #e8edf2;
      border-radius: 13px; padding: .75rem .9rem;
    }
    div[data-testid="stDataFrame"] {
      border: 1px solid #e6ebf1; border-radius: 12px; overflow: hidden;
    }
    .footer {
      text-align: center; color: #8391a2;
      font-size: .77rem; padding: 1.1rem .3rem .2rem .3rem;
      line-height: 1.6;
    }
    @media (max-width: 700px) {
      .main .block-container { padding-left: 1rem; padding-right: 1rem; }
      .hero { padding: 1.35rem 1.15rem; border-radius: 18px; }
      .hero h1 { font-size: 2rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# Bilingual copy and display helpers
# ---------------------------------------------------------------------
def bilingual(cn, en):
    return f"{cn}  /  {en}"


def section_title(number, cn, en, description_cn, description_en):
    st.markdown(f'<div class="section-kicker">SKINMATCH AI · STEP {number}</div>', unsafe_allow_html=True)
    st.header(bilingual(f"{number}. {cn}", en))
    st.markdown(
        f'<div class="step-intro">{description_cn}<br><span class="mini-en">{description_en}</span></div>',
        unsafe_allow_html=True,
    )


ZONE_EN = {
    "额头": "Forehead",
    "左脸颊": "Left cheek",
    "右脸颊": "Right cheek",
    "鼻部": "Nose",
    "下巴": "Chin",
}
BRIGHTNESS_EN = {"偏暗": "Too dark", "偏亮": "Overexposed / bright", "适中": "Acceptable"}
SHARPNESS_EN = {"可能模糊": "Possibly blurry", "一般": "Moderate", "较清晰": "Clear"}
REDNESS_LOCATION_EN = {
    "痘痘/皮损周围": "Around acne lesions",
    "没有明显痘痘的区域": "Areas without visible acne",
    "两者都有": "Both areas",
    "不确定": "Not sure",
}
ONSET_EN = {
    "不确定/没有明显关系": "Unclear / no obvious relationship",
    "使用后数小时内出现": "Within hours after use",
    "开始使用后 1–3 天出现": "1–3 days after starting",
    "连续使用数周后出现": "After several weeks of use",
    "停用后有所缓解": "Improved after stopping",
}
TREND_EN = {"不确定": "Not sure", "正在改善": "Improving", "基本不变": "Unchanged", "正在加重": "Worsening"}
SKIN_TYPE_EN = {
    "不确定": "Not sure",
    "油性": "Oily",
    "干性": "Dry",
    "混合性": "Combination",
    "中性": "Normal",
    "敏感倾向": "Sensitive-prone",
}
CONCERN_OPTIONS = {
    "痤疮/粉刺 · Acne / breakouts": "痤疮/粉刺",
    "黑头/闭口 · Blackheads / comedones": "黑头/闭口",
    "泛红 · Redness": "泛红",
    "干燥/紧绷 · Dryness / tightness": "干燥/紧绷",
    "脱皮 · Peeling": "脱皮",
    "敏感/刺痛 · Sensitivity / stinging": "敏感/刺痛",
    "肤色不均 · Uneven skin tone": "肤色不均",
}
SKIN_OPTIONS = {f"{cn} · {en}": cn for cn, en in SKIN_TYPE_EN.items()}
REDNESS_OPTIONS = {f"{cn} · {en}": cn for cn, en in REDNESS_LOCATION_EN.items()}
ONSET_OPTIONS = {f"{cn} · {en}": cn for cn, en in ONSET_EN.items()}
TREND_OPTIONS = {f"{cn} · {en}": cn for cn, en in TREND_EN.items()}

PRODUCT_MATCH_REASON_EN = {
    "作为痤疮管理候选；需结合原有 AI 结果、既往使用和耐受情况进一步确认。":
        "An acne-care candidate; confirm suitability against the original AI result, prior use and tolerance history.",
    "与导入的原有 AI 推荐结果一致，并通过当前规则筛选；仍需核对实际适用性。":
        "Matches an imported original-AI recommendation and passed the current rule screen; suitability still needs confirmation.",
    "作为温和清洁/基础保湿支持候选，不替代痤疮治疗。":
        "A supportive gentle-cleansing or basic-moisturizing option; it does not replace acne treatment.",
    "仅展示基础清洁候选；若仍不适，请寻求专业评估。":
        "Only a basic cleansing option is shown; seek professional assessment if discomfort continues.",
}

PRODUCT_COPY = {
    "lrp_adapalene": {
        "type": "活性祛痘产品 · 外用维 A 类 / Active acne care · Topical retinoid",
        "ingredient": "阿达帕林 0.1%（以当地包装标签为准） / Adapalene 0.1% (verify local label)",
        "role": "痤疮管理活性产品候选；不是基础保湿产品。 / An active acne-care option; not a basic moisturizer.",
        "caution": "可能出现干燥、脱屑和刺激。孕期、备孕、哺乳或有特殊皮肤情况时，先咨询医疗专业人员；遵循当地标签。 / May cause dryness, peeling or irritation. Seek professional advice for pregnancy, trying to conceive, breastfeeding or special skin conditions; follow the local label.",
    },
    "cerave_bha_cleanser": {
        "type": "活性清洁产品 · 水杨酸 / Active cleanser · Salicylic acid",
        "ingredient": "常见美国版本含 2% 水杨酸；不同市场配方需核对标签。 / Common US version contains 2% salicylic acid; formulations vary by market.",
        "role": "用于痤疮/粉刺管理的清洁产品候选。 / A cleanser option for acne and comedone care.",
        "caution": "可能引起干燥或刺激；与其他酸类或祛痘活性产品叠加时需谨慎。 / May cause dryness or irritation; use caution when combining with other exfoliating or acne actives.",
    },
    "cerave_bpo_cleanser": {
        "type": "活性清洁产品 · 过氧化苯甲酰 / Active cleanser · Benzoyl peroxide",
        "ingredient": "常见美国版本含 4% 过氧化苯甲酰；不同市场配方需核对标签。 / Common US version contains 4% benzoyl peroxide; formulations vary by market.",
        "role": "用于痤疮管理的清洁产品候选。 / A cleanser option for acne care.",
        "caution": "可能引起干燥、刺激，并可能漂白织物；避免自行叠加其他刺激性活性产品。 / May cause dryness or irritation and can bleach fabrics; avoid self-combining with other irritating actives.",
    },
    "cerave_hydrating_cleanser": {
        "type": "基础护理 · 温和清洁 / Basic care · Gentle cleansing",
        "ingredient": "常见配方含神经酰胺和透明质酸等保湿相关成分；请核对当地包装。 / Common formulas include ceramides and hyaluronic acid; verify the local label.",
        "role": "温和清洁候选，不是祛痘药物。 / A gentle cleanser option, not an acne medication.",
        "caution": "个体仍可能对任何配方成分不适；以实际产品标签为准。 / Any formula may cause individual intolerance; check the product label.",
    },
    "cerave_pm_lotion": {
        "type": "基础护理 · 保湿 / Basic care · Moisturizing",
        "ingredient": "常见配方含神经酰胺、烟酰胺和透明质酸等；请核对当地包装。 / Common formulas include ceramides, niacinamide and hyaluronic acid; verify the local label.",
        "role": "基础保湿候选，可作为护肤方案中的支持步骤。 / A basic moisturizer option that can support a skincare routine.",
        "caution": "不用于替代痤疮治疗；如使用后持续不适，应停止自行尝试并寻求专业意见。 / Does not replace acne treatment; if persistent discomfort occurs, stop self-experimentation and seek professional advice.",
    },
}

TOLERANCE_ACTIONS_EN = {
    "暂不进行自动产品加购或活性成分叠加。": "Do not automatically add products or layer additional active ingredients.",
    "尽快寻求医疗专业人员评估；呼吸困难或喉咙紧缩等情况应立即联系急救服务。": "Seek prompt medical assessment. For breathing difficulty or throat tightness, contact emergency services immediately.",
    "不要依靠自拍或本评分自行判断过敏、感染或屏障损伤。": "Do not use selfies or this score to self-diagnose allergy, infection or skin-barrier damage.",
    "暂停新增活性成分和自行叠加产品；对正在使用的可疑产品，按说明及专业意见处理。": "Pause introducing or layering new actives. For a suspected product, follow its label and professional advice.",
    "若症状明显、持续或加重，联系皮肤科/医疗专业人员。": "Contact a dermatologist or healthcare professional if symptoms are significant, persistent or worsening.",
    "在症状得到评估前，产品匹配优先显示温和清洁与基础保湿候选，不自动推荐新的祛痘活性产品。": "Until symptoms are assessed, prioritize gentle cleansing and basic moisturizing options; do not automatically suggest new acne actives.",
    "先检查产品使用频率、叠加成分和近期新增产品，不要自动增加用量。": "Review frequency, ingredient combinations and recently introduced products; do not automatically increase the amount used.",
    "暂缓同时引入多个新的活性产品；关注症状是否持续或加重。": "Avoid starting several new active products at once; monitor whether symptoms persist or worsen.",
    "可查看温和清洁和基础保湿候选；如不适持续，寻求专业意见。": "Consider gentle cleansing and basic moisturizing options; seek professional advice if discomfort persists.",
    "目前问卷未显示明显高风险信号，但不能据此证明产品一定适合。": "The questionnaire does not show obvious high-risk signals, but this does not prove a product is suitable.",
    "按照产品标签和专业建议使用，逐一引入新产品并继续记录变化。": "Follow product labels and professional advice; introduce products one at a time and keep tracking changes.",
    "如出现持续刺激、明显肿胀或症状恶化，重新评估并寻求专业意见。": "Reassess and seek professional advice if persistent irritation, marked swelling or worsening symptoms occur.",
}
EFFICACY_ACTIONS_EN = {
    "先核对使用依从性、产品使用时间、使用方式和是否有新产品加入。": "First review adherence, duration and method of use, and whether any new products were introduced.",
    "不要仅凭改善变慢就自动增加用量、叠加活性成分或认定产生耐药性。": "Do not automatically increase usage, layer actives or assume tolerance has developed simply because improvement has slowed.",
    "若持续无改善、明显恶化或出现疼痛性/广泛皮损，考虑专业评估。": "Consider professional assessment if there is no sustained improvement, marked worsening, or painful/widespread lesions.",
}


def bilingual_reason(text):
    """Translate the transparent rule-engine explanation while retaining the Chinese original."""
    if text.startswith("泛红 ") and "，干燥 " in text:
        m = re.search(r"泛红 (\d+)/3，干燥 (\d+)/3，刺痛 (\d+)/3，脱皮 (\d+)/3", text)
        if m:
            r, d, s, p = m.groups()
            return f"泛红 {r}/3，干燥 {d}/3，刺痛 {s}/3，脱皮 {p}/3。  /  Redness {r}/3, dryness {d}/3, stinging {s}/3, peeling {p}/3."
    if text.startswith("泛红位置："):
        return text + "  /  Redness location: user-reported location."
    if text.startswith("与产品使用的时间关系："):
        value = text.split("：", 1)[1].rstrip("。")
        return text + f"  /  Relationship to product use: {ONSET_EN.get(value, value)}."
    if text.startswith("近期症状趋势："):
        value = text.split("：", 1)[1].rstrip("。")
        return text + f"  /  Recent symptom trend: {TREND_EN.get(value, value)}."
    if text.startswith("当前产品暴露记录："):
        value = text.split("：", 1)[1].rstrip("。")
        return text + f"  /  Current product exposure: {value}."
    if text.startswith("尚未记录当前使用产品"):
        return text + "  /  Current products have not been recorded, so product exposure cannot be assessed."
    if text.startswith("基准皮损数量："):
        return text + "  /  Baseline and current lesion counts are user-entered; time is based on the reported routine."
    if text.startswith("已记录使用时间："):
        return text + "  /  Reported duration of use."
    if text.startswith("数量由用户确认录入"):
        return text + "  /  Counts are user-confirmed, not automatically detected by the image model."
    if text.startswith("最近三次随访"):
        return text + "  /  Small changes across the latest three follow-ups may suggest a plateau; this does not indicate drug resistance."
    if text.startswith("至少需要三次"):
        return text + "  /  At least three time-ordered follow-ups are needed for an initial plateau screen."
    if text.startswith("开始治疗时的皮损数量"):
        return text + "  /  A baseline lesion count is needed before an improvement rate can be calculated."
    return text


# ---------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------
DEFAULTS = {
    "input_data": None,
    "image_results": None,
    "tolerance_result": None,
    "efficacy_result": None,
    "followups": [],
    "sample_interest": False,
    "original_ai": {},
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value

# ---------------------------------------------------------------------
# Brand header
# ---------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">PERSONALIZED SKINCARE INTELLIGENCE · 个性化护肤智能管理</div>
      <h1>SkinMatch AI</h1>
      <div class="hero-sub">Beyond Product Recommendation — Into Continuous Skin Care.</div>
      <div class="hero-cn">不止于产品推荐，更关注长期耐受性、真实疗效与动态护肤管理。</div>
      <div class="hero-pills">
        <span class="hero-pill">Tolerance Monitoring · 耐受性监测</span>
        <span class="hero-pill">Efficacy Tracking · 疗效追踪</span>
        <span class="hero-pill">Adaptive Matching · 动态产品匹配</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="notice"><b>演示说明 / Demo notice:</b> 本项目为创新方案原型，不是欧莱雅官方系统、医疗器械或诊断工具。'
    '图像特征和规则评分仅供概念演示，不可用于诊断皮肤疾病、判断药物耐药或替代医疗建议。'
    '<br><span class="mini-en">This is an innovation prototype, not an official L’Oréal system, medical device or diagnostic tool. '
    'Image features and rule-based scores are demonstrative only and must not be used to diagnose skin disease, determine drug resistance or replace professional advice.</span></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### SkinMatch AI")
    st.caption("Bilingual Business Competition Prototype · 中英双语商赛原型")
    st.divider()
    st.markdown("**产品流程 / Product Journey**")
    for cn, en in [
        ("用户输入", "User Input"),
        ("图像处理", "Image Processing"),
        ("耐受性分析", "Tolerance Monitoring"),
        ("疗效分析", "Efficacy Tracking"),
        ("产品匹配", "Product Matching"),
        ("持续监测", "Continuous Monitoring"),
    ]:
        st.markdown(f"• {cn}  \n  <span class='mini-en'>{en}</span>", unsafe_allow_html=True)
    st.divider()
    st.markdown("**隐私与安全 / Privacy & Safety**")
    st.caption(
        "上传照片会传输至运行本应用的服务器进行处理。当前原型不会将照片写入随访历史。"
        "正式面向公众前，需要完善用户授权、身份验证、加密存储、访问控制和删除机制。"
    )
    st.caption(
        "Uploaded photos are transmitted to the app host for processing. This prototype does not save photos in follow-up history. "
        "Before public launch, implement consent, authentication, encryption, access controls and deletion workflows."
    )

tabs = st.tabs([
    "1 · 用户输入 / User Input",
    "2 · 图像处理 / Image Processing",
    "3A · 耐受性 / Tolerance",
    "3B · 疗效 / Efficacy",
    "4 · 产品匹配 / Product Matching",
    "5 · 持续监测 / Monitoring",
])

# ---------------------------------------------------------------------
# 1. USER INPUT
# ---------------------------------------------------------------------
with tabs[0]:
    section_title(
        1, "用户输入", "User Input",
        "选择一种方式开始。问卷、历史记录和原有 AI 结果导入均为可选项。",
        "Choose one way to begin. Questionnaire details, history and original-AI import are optional.",
    )

    image_mode = st.radio(
        "选择分析方式 / Select an analysis method",
        [
            "Single Selfie · 单张自拍（免费基础版 / Free Basic）",
            "Three-angle Selfie · 三角度自拍（免费进阶版 / Free Plus）",
            "Professional Skin Analysis · 专业皮肤检测（付费服务 / Paid Service）",
        ],
        index=0,
        help="只需选择一种方式即可开始。 / Select one option to get started.",
    )

    uploaded_images = []
    if image_mode.startswith("Single Selfie"):
        st.markdown(
            '<div class="soft-card"><b>快速开始 · Quick Start</b><br>上传一张自然光下的正面照片。'
            '<span class="mini-en">Upload one front-facing photo in natural light.</span></div>',
            unsafe_allow_html=True,
        )
        one = st.file_uploader(
            "正面自拍 / Front-facing selfie",
            type=["jpg", "jpeg", "png"],
            key="single_photo",
            help="自然光、无滤镜、无浓妆、面部无遮挡。 / Natural light, no filter, minimal makeup, face unobstructed.",
        )
        if one:
            uploaded_images = [one]

    elif image_mode.startswith("Three-angle"):
        st.markdown(
            '<div class="soft-card"><b>更全面的面部观察 · More Complete Facial View</b><br>'
            '分别上传正面、左侧和右侧照片，以便比较不同面部区域。'
            '<span class="mini-en">Upload front, left and right views to compare different facial zones.</span></div>',
            unsafe_allow_html=True,
        )
        col_front, col_left, col_right = st.columns(3)
        with col_front:
            front = st.file_uploader("1. 正面 / Front", type=["jpg", "jpeg", "png"], key="front_photo")
        with col_left:
            left = st.file_uploader("2. 左侧 / Left", type=["jpg", "jpeg", "png"], key="left_photo")
        with col_right:
            right = st.file_uploader("3. 右侧 / Right", type=["jpg", "jpeg", "png"], key="right_photo")
        uploaded_images = [f for f in [front, left, right] if f is not None]

    else:
        st.markdown(
            """
            <div class="paid-card">
              <span class="paid-label">PAID PROFESSIONAL SERVICE · 付费专业服务</span>
              <h3 style="margin:.65rem 0 .3rem 0;">专业皮肤检测 · Professional Skin Analysis</h3>
              <p style="margin:.2rem 0 .55rem 0;"><b>从日常自拍升级到专业设备辅助的皮肤洞察。<br>
              Go beyond everyday selfies with professional technology-assisted skin insights.</b></p>
              <ul>
                <li><b>专业面部成像 / Professional imaging:</b> 使用专业成像设备获取标准化、多角度图像，补充普通自拍的信息。 / Standardized multi-angle imaging can complement everyday selfies.</li>
                <li><b>生物标志物分析 / Biomarker analysis:</b> 在服务开放的门店，Cell BioPrint 技术可结合皮肤采样与 lab-on-a-chip 分析蛋白质生物标志物。 / Where available, Cell BioPrint combines skin sampling with lab-on-a-chip analysis of protein biomarkers.</li>
                <li><b>个性化护肤洞察 / Personalized skincare insights:</b> 为理解皮肤状态与后续护肤选择提供额外参考。 / Adds information to support skin understanding and future skincare choices.</li>
                <li><b>动态追踪基准 / Monitoring baseline:</b> 将专业报告与日常照片、症状及产品使用记录结合，辅助后续追踪。 / A professional report can complement ongoing photo, symptom and product-use tracking.</li>
              </ul>
              <p style="margin:.45rem 0 0 0;color:#8b5a1f;font-size:.86rem;">
                具体服务项目、门店开放情况及价格以当地官方信息为准。此原型尚未连接仪器、预约或支付系统。
                <br>Availability, participating stores and pricing must be confirmed locally through official channels. This prototype is not connected to devices, booking or payment.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            "**欧莱雅技术参考 / L’Oréal technology reference:** "
            "[Lancôme Cell BioPrint 官方介绍 / Official overview](https://www.loreal.com/en/articles/science-and-technology/cell-bioprint/)"
        )
        st.caption(
            "重要说明：Cell BioPrint 是皮肤生物标志物与个性化护肤分析技术，不是痤疮药物耐受性检测。"
            " / Cell BioPrint is a biomarker-based skincare analysis technology, not a test for acne-drug tolerance."
        )

    # Optional details remain collapsed to keep the first interaction simple.
    concerns = []
    skin_type = "不确定"
    redness = dryness = stinging = peeling = 0
    redness_location = "不确定"
    onset = "不确定/没有明显关系"
    symptom_trend = "不确定"
    current_products = []
    active_use_frequency = "不适用/不确定"
    product_start = date.today()
    baseline_count = 0
    current_count = 0
    elapsed_weeks = 0.0
    severe_swelling = blistering = severe_pain = breathing_issue = False
    original_concerns_text = ""
    original_products_text = ""
    original_json = None

    with st.expander("可选补充信息 / Optional Details — 不填也可以开始 / Not required to start"):
        st.caption(
            "补充信息可以帮助耐受性和疗效分析更完整，但不会阻止用户开始。"
            " / These details can improve tolerance and efficacy analysis, but are not required."
        )
        selected_concerns = st.multiselect(
            "目前最想改善的问题 / Main skin concerns",
            list(CONCERN_OPTIONS.keys()),
        )
        concerns = [CONCERN_OPTIONS[x] for x in selected_concerns]
        skin_label = st.selectbox("自我判断的肤质 / Self-reported skin type", list(SKIN_OPTIONS.keys()))
        skin_type = SKIN_OPTIONS[skin_label]

        q1, q2 = st.columns(2)
        with q1:
            redness = st.slider("泛红程度 / Redness", 0, 3, 0, help="0 = 无 / None · 3 = 明显 / Severe")
            dryness = st.slider("干燥或紧绷 / Dryness or tightness", 0, 3, 0)
        with q2:
            stinging = st.slider("刺痛或灼热 / Stinging or burning", 0, 3, 0)
            peeling = st.slider("脱皮程度 / Peeling", 0, 3, 0)

        redness_label = st.radio("泛红主要位置 / Main redness location", list(REDNESS_OPTIONS.keys()))
        redness_location = REDNESS_OPTIONS[redness_label]
        onset_label = st.selectbox("症状与产品使用的时间关系 / Timing relative to product use", list(ONSET_OPTIONS.keys()))
        onset = ONSET_OPTIONS[onset_label]
        trend_label = st.selectbox("近期症状趋势 / Recent symptom trend", list(TREND_OPTIONS.keys()))
        symptom_trend = TREND_OPTIONS[trend_label]

        product_options = [p["name"] for p in PRODUCTS]
        current_products = st.multiselect(
            "目前正在使用的重点产品 / Priority products currently in use",
            product_options,
        )
        active_use_frequency = st.selectbox(
            "活性产品总体使用频率 / Active-product frequency",
            [
                "不适用/不确定 · N/A / Not sure",
                "每周 1–2 次 · 1–2 times per week",
                "每周 3–4 次 · 3–4 times per week",
                "每天一次 · Once daily",
                "每天两次或更多 · Twice daily or more",
            ],
        )
        product_start = st.date_input("当前方案开始日期 / Routine start date", value=date.today())

        st.markdown("**疗效基准（可选） / Efficacy baseline (optional)**")
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            baseline_count = st.number_input("开始时皮损数量 / Baseline lesion count", min_value=0, max_value=500, value=0)
        with ec2:
            current_count = st.number_input("当前皮损数量 / Current lesion count", min_value=0, max_value=500, value=0)
        with ec3:
            elapsed_weeks = st.number_input("已使用周数 / Weeks of use", min_value=0.0, max_value=104.0, value=0.0, step=0.5)

        st.markdown("**安全提示（如有请勾选） / Safety flags (check if applicable)**")
        severe_swelling = st.checkbox("明显面部或眼周肿胀 / Significant facial or eye-area swelling")
        blistering = st.checkbox("水疱、破溃或明显渗液 / Blisters, open skin or significant oozing")
        severe_pain = st.checkbox("严重疼痛或快速恶化 / Severe pain or rapid worsening")
        breathing_issue = st.checkbox("呼吸困难、喉咙紧缩或全身严重过敏表现 / Breathing difficulty, throat tightness or severe systemic allergic symptoms")

    with st.expander("可选：导入原有欧莱雅 AI 结果 / Optional: Import Existing L’Oréal AI Results"):
        st.caption(
            "当前为手动或 JSON 导入演示；正式连接需要欧莱雅授权 API 或数据接口。"
            " / This is a manual or JSON import demo; an authorized L’Oréal API or data interface is required for a live integration."
        )
        original_concerns_text = st.text_input(
            "原有 AI 识别的问题 / Concerns identified by the original AI",
            placeholder="例如：痤疮、油性、毛孔明显 / e.g. acne, oily skin, visible pores",
        )
        original_products_text = st.text_input(
            "原有 AI 推荐产品（逗号分隔） / Products recommended by the original AI (comma-separated)",
            placeholder="e.g. CeraVe Acne Control Cleanser",
        )
        original_json = st.file_uploader(
            "上传原有 AI 结果 JSON / Upload original-AI result JSON",
            type=["json"],
            key="original_ai_json",
        )

    consent = st.checkbox(
        "我确认有权上传照片，并理解本工具仅供演示，不构成医学诊断。"
        " / I confirm I have the right to upload these photos and understand this is a demo, not a medical diagnosis."
    )

    if st.button("开始分析 / Start Analysis", type="primary", use_container_width=True):
        is_professional = image_mode.startswith("Professional")
        if uploaded_images and not consent:
            st.error("上传照片前，请确认照片使用授权和演示工具说明。 / Please confirm photo-use rights and the demo notice before uploading.")
        elif not is_professional and not uploaded_images:
            st.error("请先上传照片，或选择付费专业检测入口。 / Upload the required photo(s), or choose the paid professional-analysis option.")
        elif image_mode.startswith("Three-angle") and len(uploaded_images) != 3:
            st.error("三角度自拍需要上传正面、左侧和右侧三张照片。 / Three-angle analysis requires all three photos: front, left and right.")
        else:
            image_payloads = [f.getvalue() for f in uploaded_images]
            imported = {}
            if original_json is not None:
                try:
                    imported = json.loads(original_json.getvalue().decode("utf-8"))
                    if not isinstance(imported, dict):
                        imported = {}
                except Exception:
                    st.error("JSON 文件无法读取，请检查格式。 / The JSON file could not be read. Please check its format.")
                    imported = {}
            manual_products = [x.strip() for x in original_products_text.split(",") if x.strip()]
            original_ai = {
                **imported,
                "skin_concerns": imported.get("skin_concerns", original_concerns_text),
                "recommended_products": imported.get("recommended_products", manual_products),
            }
            st.session_state.input_data = {
                "image_mode": image_mode,
                "images": image_payloads,
                "professional_route": is_professional,
                "concerns": concerns,
                "skin_type": skin_type,
                "redness": redness,
                "dryness": dryness,
                "stinging": stinging,
                "peeling": peeling,
                "redness_location": redness_location,
                "onset": onset,
                "symptom_trend": symptom_trend,
                "current_products": current_products,
                "active_use_frequency": active_use_frequency,
                "product_start": str(product_start),
                "baseline_count": int(baseline_count),
                "current_count": int(current_count),
                "elapsed_weeks": float(elapsed_weeks),
                "severe_swelling": severe_swelling,
                "blistering": blistering,
                "severe_pain": severe_pain,
                "breathing_issue": breathing_issue,
            }
            st.session_state.original_ai = original_ai
            st.session_state.image_results = None
            st.session_state.tolerance_result = None
            st.session_state.efficacy_result = None
            st.session_state.sample_interest = False
            st.session_state.pop("match_result", None)
            if is_professional:
                st.session_state["testing_interest"] = {
                    "service": "Cell BioPrint / professional imaging information",
                    "status": "Awaiting official store availability and verified pricing",
                    "date": str(date.today()),
                }
                st.success(
                    "已记录付费专业检测意向。当前演示版尚未连接官方预约、支付或设备数据。"
                    " / Professional-testing interest recorded. This demo is not connected to official booking, payment or device data."
                )
            else:
                st.success("输入已保存，请进入第 2 步。 / Your input is saved. Continue to Step 2.")
    if st.session_state.input_data:
        d = st.session_state.input_data
        st.info(
            f"当前选择 / Selected: {d['image_mode']} · {len(d['images'])} 张照片 / photo(s)"
        )
        if st.session_state.original_ai:
            with st.expander("查看已导入的原有 AI 结果 / View imported original-AI results"):
                st.json(st.session_state.original_ai)


# ---------------------------------------------------------------------
# 2. IMAGE PROCESSING
# ---------------------------------------------------------------------
with tabs[1]:
    section_title(
        2, "图像处理", "Image Processing",
        "检查图像质量、人脸定位和基础颜色特征，并尝试提取五个面部区域的实验性信号。",
        "Check image quality, face localization and basic colour features, with experimental signals from five facial zones.",
    )
    st.warning(
        "当前版本不是经过临床验证的痤疮识别模型，不会自动诊断黑头、闭口、丘疹或脓疱。"
        "面部颜色指标受光线、肤色、相机和妆容影响，不能单独判断炎症或皮肤屏障状态。"
        " / This is not a clinically validated acne-recognition model. Colour metrics are affected by lighting, skin tone, camera and makeup; they cannot independently determine inflammation or skin-barrier status."
    )
    d = st.session_state.input_data
    if not d:
        st.info("请先完成第 1 步。 / Please complete Step 1 first.")
    elif d.get("professional_route") and not d["images"]:
        st.success("已选择付费专业检测路径。 / Professional-testing path selected.")
        st.markdown(
            "了解 [Lancôme Cell BioPrint 官方技术介绍 / official technology overview]"
            "(https://www.loreal.com/en/articles/science-and-technology/cell-bioprint/)，"
            "并向当地官方门店确认服务开放情况、项目价格和预约方式。"
            " / Contact an official local store to confirm availability, pricing and booking."
        )
        st.info(
            "专业检测报告尚未接入本演示版。未来可通过授权接口导入报告，与日常自拍和随访记录一起用于后续分析。"
            " / Professional reports are not connected in this demo. In a future authorized integration, reports could be combined with selfies and follow-up records."
        )
    elif not d["images"]:
        st.info("本次未上传自拍。可在 3A/3B 中使用自愿填写的信息。 / No selfie was uploaded. Optional self-reported details can still be used in Steps 3A and 3B.")
    else:
        if st.button("运行图像质量与基础特征分析 / Run Image Quality & Feature Check", type="primary"):
            results = []
            for idx, payload in enumerate(d["images"]):
                results.append(analyze_image_bytes(payload, image_index=idx + 1))
            st.session_state.image_results = results

        results = st.session_state.image_results
        if results:
            for result in results:
                st.subheader(f"照片 {result['image_index']} / Photo {result['image_index']}")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("分辨率 / Resolution", result["resolution"])
                m2.metric("亮度 / Brightness", f"{result['brightness_label']} / {BRIGHTNESS_EN.get(result['brightness_label'], '')}")
                m3.metric("清晰度 / Sharpness", f"{result['sharpness_label']} / {SHARPNESS_EN.get(result['sharpness_label'], '')}")
                face_label = "检测到 / Detected" if result["face_detected"] else "未检测到 / Not detected"
                m4.metric("人脸定位 / Face localization", face_label)
                if result["warnings"]:
                    for warning in result["warnings"]:
                        warning_en = {
                            "未检测到可靠的人脸框；请使用正面、无遮挡、自然光照片。": "No reliable face box detected; use a front-facing, unobstructed photo in natural light.",
                            "照片偏暗，颜色分析可信度较低。": "The photo is dark; colour analysis may be less reliable.",
                            "照片可能过曝，颜色分析可信度较低。": "The photo may be overexposed; colour analysis may be less reliable.",
                            "照片可能模糊，建议重新拍摄。": "The photo may be blurry; consider taking it again.",
                            "照片分辨率较低。": "The photo resolution is low.",
                        }.get(warning, "")
                        st.caption(f"⚠️ {warning} {warning_en}")
                if result["face_detected"]:
                    st.write("五个区域（仅用于定位和实验性颜色统计） / Five zones (localization and experimental colour statistics only):")
                    zone_df = pd.DataFrame(result["zones"])
                    if not zone_df.empty:
                        zone_df = zone_df.rename(columns={
                            "面部区域": "面部区域 / Facial zone",
                            "实验性红色通道偏差": "实验性红色通道偏差 / Experimental red-channel deviation",
                            "说明": "说明 / Note",
                        })
                        zone_df["面部区域 / Facial zone"] = zone_df["面部区域 / Facial zone"].map(
                            lambda x: f"{x} / {ZONE_EN.get(x, x)}"
                        )
                        zone_df["说明 / Note"] = "仅为颜色特征，不代表临床泛红程度 / Colour feature only; not a clinical redness measure"
                        st.dataframe(zone_df, use_container_width=True, hide_index=True)
                else:
                    st.caption("未可靠定位人脸，跳过区域特征提取。请尝试自然光、正面、无遮挡照片。 / Face localization was unreliable; try natural light and a front-facing, unobstructed photo.")
            st.success("图像处理完成。结果仅供后续分析参考。 / Image processing is complete. Results are for reference in later analysis.")
        else:
            st.caption("上传照片后点击上方按钮运行分析。 / Upload photo(s), then run the analysis above.")


# ---------------------------------------------------------------------
# 3A. TOLERANCE
# ---------------------------------------------------------------------
with tabs[2]:
    section_title(
        "3A", "耐受性分析", "Tolerance Monitoring",
        "与 3B 疗效分析并列运行，重点分析泛红、干燥、刺痛、脱皮及其与产品使用的时间关系。",
        "Runs in parallel with Step 3B, focusing on redness, dryness, stinging, peeling and timing relative to product use.",
    )
    d = st.session_state.input_data
    if not d:
        st.info("请先完成第 1 步。 / Please complete Step 1 first.")
    else:
        if st.button("运行耐受性分析 / Run Tolerance Analysis", type="primary", key="run_tolerance"):
            st.session_state.tolerance_result = calculate_tolerance(d)
        result = st.session_state.tolerance_result
        if result:
            level_en = result["level"]
            level_cn = {"LOW": "低风险", "MODERATE": "中等风险", "HIGH": "高风险", "URGENT REVIEW": "需要紧急评估"}.get(level_en, level_en)
            st.markdown('<div class="risk-card">', unsafe_allow_html=True)
            c1, c2 = st.columns([1, 2])
            with c1:
                st.metric("耐受风险 / Tolerance Risk", f"{level_cn} / {level_en}")
            with c2:
                st.metric("规则评分 / Demonstration Score", f"{result['score']:.1f} / 15")
                st.progress(min(1.0, result["score"] / 15))
            st.markdown("</div>", unsafe_allow_html=True)

            redness_class_en = {
                "R1 · 痤疮/皮损周围泛红（用户反馈）": "R1 · Redness around acne lesions (self-reported)",
                "R2 · 非皮损区域泛红（用户反馈）": "R2 · Redness in non-lesion areas (self-reported)",
                "R1 + R2 · 两类区域均有泛红（用户反馈）": "R1 + R2 · Redness in both areas (self-reported)",
                "未分类 · 需要进一步确认": "Unclassified · Further clarification needed",
            }.get(result["redness_class"], "")
            st.markdown(f"**泛红分类 / Redness category:** {result['redness_class']}  \n{redness_class_en}")
            onset_value = ONSET_EN.get(result["onset"], result["onset"])
            trend_value = TREND_EN.get(result["symptom_trend"], result["symptom_trend"])
            st.markdown(
                f"**症状时间关系 / Symptom timing:** {result['onset']} / {onset_value}  \n"
                f"**近期趋势 / Recent trend:** {result['symptom_trend']} / {trend_value}"
            )
            st.markdown("**分析依据 / Analysis Rationale**")
            for item in result["reasons"]:
                st.write(f"- {bilingual_reason(item)}")
            st.markdown("**建议的下一步 / Suggested Next Steps**")
            for item in result["actions"]:
                st.markdown(f"- {item}  \n  <span class='mini-en'>{TOLERANCE_ACTIONS_EN.get(item, '')}</span>", unsafe_allow_html=True)
            if result["urgent"]:
                st.error(
                    "检测到严重警示表现。请优先寻求及时医疗帮助；如有呼吸困难、喉咙紧缩或全身严重过敏表现，请立即联系当地急救服务。"
                    " / Serious warning signs were selected. Seek prompt medical care; for breathing difficulty, throat tightness or severe systemic allergic symptoms, contact emergency services immediately."
                )
            st.caption(
                "此评分是透明的规则引擎示例，不是临床量表，也不能证明某款产品导致了症状。"
                " / This transparent rule-based score is a demonstration, not a clinical scale, and cannot prove that a product caused symptoms."
            )
        else:
            st.info("点击按钮生成 3A 耐受性结果。 / Click the button to generate the Step 3A tolerance result.")


# ---------------------------------------------------------------------
# 3B. EFFICACY
# ---------------------------------------------------------------------
with tabs[3]:
    section_title(
        "3B", "疗效分析", "Efficacy Tracking",
        "与 3A 耐受性分析并列运行，重点分析皮损数量变化、改善率、改善速度和平台期。",
        "Runs in parallel with Step 3A, focusing on lesion-count change, improvement rate, improvement speed and potential plateau.",
    )
    d = st.session_state.input_data
    if not d:
        st.info("请先完成第 1 步。 / Please complete Step 1 first.")
    else:
        if st.button("运行疗效分析 / Run Efficacy Analysis", type="primary", key="run_efficacy"):
            st.session_state.efficacy_result = calculate_efficacy(
                baseline=d["baseline_count"],
                current=d["current_count"],
                weeks=d["elapsed_weeks"],
                followups=get_followups(st.session_state),
            )
        result = st.session_state.efficacy_result
        if result:
            improvement = result["improvement_label"]
            if improvement == "缺少基准值":
                improvement = "缺少基准值 / Baseline needed"
            speed = result["speed_label"]
            if speed.endswith(" 个/周"):
                speed = speed.replace(" 个/周", " 个/周 / lesions per week")
            elif speed == "缺少基准值":
                speed = "缺少基准值 / Baseline needed"
            elif speed == "需要填写使用周数":
                speed = "需要填写使用周数 / Duration needed"
            plateau = {
                "可能出现平台期": "可能出现平台期 / Possible plateau",
                "尚无明显平台期信号": "尚无明显平台期信号 / No clear plateau signal",
                "数据不足": "数据不足 / Insufficient data",
            }.get(result["plateau_label"], result["plateau_label"])
            a, b, c = st.columns(3)
            a.metric("改善率 / Improvement Rate", improvement)
            b.metric("改善速度 / Improvement Speed", speed)
            c.metric("平台期 / Plateau", plateau)
            st.markdown("**分析依据 / Analysis Rationale**")
            for item in result["reasons"]:
                st.write(f"- {bilingual_reason(item)}")
            st.markdown("**下一步建议 / Suggested Next Steps**")
            for item in result["actions"]:
                st.markdown(f"- {item}  \n  <span class='mini-en'>{EFFICACY_ACTIONS_EN.get(item, '')}</span>", unsafe_allow_html=True)
            st.caption(
                "皮损数量由用户确认录入，并非图像模型自动计数。单次照片不能可靠证明疗效或耐药性。"
                " / Lesion counts are user-confirmed, not automatically counted by the image model. A single photo cannot reliably prove efficacy or drug resistance."
            )
        else:
            st.info("点击按钮生成 3B 疗效结果。 / Click the button to generate the Step 3B efficacy result.")

        history = get_followups(st.session_state)
        if history:
            st.markdown("**已记录的随访趋势 / Recorded Follow-up Trend**")
            hist_df = pd.DataFrame(history)
            if "lesion_count" in hist_df.columns:
                chart_df = hist_df.rename(columns={"lesion_count": "皮损数量 / Lesion count"})
                st.line_chart(chart_df.set_index("date")["皮损数量 / Lesion count"])
            hist_df = hist_df.rename(columns={
                "date": "日期 / Date",
                "redness": "泛红 / Redness",
                "dryness": "干燥 / Dryness",
                "stinging": "刺痛 / Stinging",
                "peeling": "脱皮 / Peeling",
                "lesion_count": "皮损数量 / Lesion count",
                "adherence": "依从性 / Adherence",
                "notes": "备注 / Notes",
            })
            st.dataframe(hist_df, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------
# 4. PRODUCT MATCHING
# ---------------------------------------------------------------------
with tabs[4]:
    section_title(
        4, "产品匹配", "Product Matching",
        "保留原有欧莱雅 AI 的推荐结果，并叠加 3A 耐受性与 3B 疗效结果，进行候选产品匹配和安全筛选。",
        "Preserves the original L’Oréal AI recommendations and adds Step 3A tolerance and Step 3B efficacy insights for candidate matching and safety screening.",
    )
    d = st.session_state.input_data
    if not d:
        st.info("请先完成第 1 步。 / Please complete Step 1 first.")
    elif not st.session_state.tolerance_result or not st.session_state.efficacy_result:
        st.warning(
            "请先分别运行 3A Tolerance 和 3B Efficacy。两个模块是并列关系，均完成后才进入产品匹配。"
            " / Run both Step 3A Tolerance and Step 3B Efficacy first. They are parallel modules; both are required before matching."
        )
    else:
        if st.button("生成产品匹配结果 / Generate Product Matches", type="primary"):
            st.session_state.match_result = match_products(
                concerns=d["concerns"],
                skin_type=d["skin_type"],
                current_products=d["current_products"],
                tolerance=st.session_state.tolerance_result,
                efficacy=st.session_state.efficacy_result,
                original_ai=st.session_state.original_ai,
            )
        match_result = st.session_state.get("match_result")
        if match_result:
            if st.session_state.original_ai:
                with st.expander("原有 AI 推荐结果（保留并作为输入依据） / Original-AI Recommendations (Preserved as Input)"):
                    st.json(st.session_state.original_ai)

            if match_result["safety_message"]:
                st.warning(
                    match_result["safety_message"] +
                    " / The tolerance screen indicates elevated risk. Do not automatically add new acne actives; prioritize professional assessment."
                )

            st.subheader("优先匹配结果 / Priority Product Matches")
            for item in match_result["products"]:
                p = product_by_id(item["product_id"])
                copy = PRODUCT_COPY.get(p["id"], {})
                with st.container(border=True):
                    left, right = st.columns([3, 1])
                    with left:
                        st.markdown(f"**{p['name']}**")
                        st.markdown(f'<span class="product-tag">{copy.get("type", p["type"])}</span>', unsafe_allow_html=True)
                        st.write(copy.get("role", p["role"]))
                        reason_en = PRODUCT_MATCH_REASON_EN.get(item["reason"], "A candidate selected by transparent screening rules; not a prescription.")
                        st.markdown(f"**匹配理由 / Match rationale:** {item['reason']}  \n<span class='mini-en'>{reason_en}</span>", unsafe_allow_html=True)
                        st.caption(f"**关键成分 / Key ingredient information:** {copy.get('ingredient', p['ingredient_note'])}")
                        st.caption(f"**注意事项 / Caution:** {copy.get('caution', p['caution'])}")
                    with right:
                        status_en = "Candidate · Not a prescription" if "候选" in item["status"] else "Supportive care candidate"
                        st.metric("匹配状态 / Match Status", f"{item['status']} / {status_en}")
            if match_result["active_product_note"]:
                st.info(
                    match_result["active_product_note"] +
                    " / The system does not automatically stack multiple active acne products."
                )

            st.subheader("样品与品牌服务 / Samples & Brand Experience")
            st.markdown(
                """
                <div class="soft-card">
                  <b>个性化样品推荐 · Personalized Sample Suggestion</b><br>
                  根据本次分析结果展示相关样品或体验活动，帮助用户低门槛了解适合自己的产品。
                  <span class="mini-en">Surface relevant samples or trial experiences based on this session, helping users explore suitable products with a lower commitment.</span>
                  <p class="mini-en">演示卡片。实际库存、活动资格、广告频次和领取方式必须由品牌官方数据及用户授权确认。 / Demo card. Inventory, eligibility, advertising frequency and redemption must be verified through official brand data and user consent.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            sample_yes, sample_no = st.columns(2)
            with sample_yes:
                if st.button("我对相关样品感兴趣 / I'm Interested", key="sample_yes"):
                    st.session_state.sample_interest = True
            with sample_no:
                if st.button("暂不感兴趣 / Not Now", key="sample_no"):
                    st.session_state.sample_interest = False
            if st.session_state.sample_interest:
                st.success("已记录本次会话中的样品兴趣。 / Sample interest recorded for this session.")
            st.caption(
                "推荐引擎是透明规则原型，不是医疗处方。活性产品不应仅因痤疮存在而自动叠加；请按产品标签使用。"
                " / The recommendation engine is a transparent rules prototype, not a prescription. Acne alone is not a reason to automatically layer actives; follow product labels."
            )


# ---------------------------------------------------------------------
# 5. CONTINUOUS MONITORING
# ---------------------------------------------------------------------
with tabs[5]:
    section_title(
        5, "持续监测", "Continuous Monitoring",
        "通过历史记录、动态调整、个性化样品和专业检测，让用户进入持续追踪闭环。",
        "Creates an ongoing feedback loop through follow-up history, adaptive adjustments, personalized samples and optional professional testing.",
    )

    st.subheader("A. 添加随访记录 / Add a Follow-up Record")
    with st.form("followup_form"):
        f1, f2, f3 = st.columns(3)
        with f1:
            follow_date = st.date_input("随访日期 / Follow-up date", value=date.today())
            f_redness = st.slider("泛红 / Redness", 0, 3, 0, key="follow_red")
        with f2:
            f_dryness = st.slider("干燥 / Dryness", 0, 3, 0, key="follow_dry")
            f_stinging = st.slider("刺痛 / Stinging", 0, 3, 0, key="follow_sting")
        with f3:
            f_peeling = st.slider("脱皮 / Peeling", 0, 3, 0, key="follow_peel")
            f_lesions = st.number_input("当前皮损数量（用户确认） / Current lesion count (user-confirmed)", 0, 500, 0, key="follow_lesions")
        f_adherence = st.selectbox(
            "过去一周使用方案的依从性 / Routine adherence over the past week",
            [
                "基本按计划使用 · Mostly as planned",
                "偶尔漏用 · Missed occasionally",
                "经常漏用/使用不规律 · Frequently missed / irregular",
                "已暂停 · Paused",
                "不确定 · Not sure",
            ],
        )
        f_notes = st.text_area(
            "补充说明（可选） / Additional notes (optional)",
            placeholder="例如：更换产品、旅行、日晒、经期等 / e.g. product changes, travel, sun exposure, menstrual cycle",
        )
        add_record = st.form_submit_button("保存本次随访 / Save Follow-up", type="primary", use_container_width=True)
    if add_record:
        record = {
            "date": str(follow_date),
            "redness": f_redness,
            "dryness": f_dryness,
            "stinging": f_stinging,
            "peeling": f_peeling,
            "lesion_count": int(f_lesions),
            "adherence": f_adherence,
            "notes": f_notes,
        }
        add_followup(st.session_state, record)
        st.success("随访记录已保存到当前浏览器会话。 / Follow-up saved to the current app session.")

    history = get_followups(st.session_state)
    if history:
        st.subheader("B. 随访历史 / Follow-up History")
        df = pd.DataFrame(history)
        display_df = df.rename(columns={
            "date": "日期 / Date",
            "redness": "泛红 / Redness",
            "dryness": "干燥 / Dryness",
            "stinging": "刺痛 / Stinging",
            "peeling": "脱皮 / Peeling",
            "lesion_count": "皮损数量 / Lesion count",
            "adherence": "依从性 / Adherence",
            "notes": "备注 / Notes",
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        chart_df = df.copy()
        chart_df["date"] = pd.to_datetime(chart_df["date"])
        chart_df = chart_df.rename(columns={
            "redness": "泛红 / Redness",
            "dryness": "干燥 / Dryness",
            "stinging": "刺痛 / Stinging",
            "peeling": "脱皮 / Peeling",
            "lesion_count": "皮损数量 / Lesion count",
        })
        st.line_chart(chart_df.set_index("date")[[
            "泛红 / Redness", "干燥 / Dryness", "刺痛 / Stinging",
            "脱皮 / Peeling", "皮损数量 / Lesion count"
        ]])
        csv_bytes = export_followups(history)
        st.download_button(
            "下载随访记录 CSV / Download Follow-up CSV",
            data=csv_bytes,
            file_name="skinmatch_followup_history.csv",
            mime="text/csv",
        )
    else:
        st.info("尚无随访记录。用户可自主选择是否记录；照片不会自动保存。 / No follow-ups yet. Recording is optional; photos are not automatically saved.")

    st.divider()
    st.subheader("C. 专业检测 / Professional Testing")
    st.write(
        "专业成像与生物标志物检测是可选增值服务。正式上线前，必须导入经过品牌或门店核实的项目、地址、收费和预约链接。"
        " / Professional imaging and biomarker testing are optional paid services. Verified service details, addresses, prices and booking links must be supplied by the brand or participating stores before launch."
    )
    city = st.text_input("用户所在城市 / User city", placeholder="例如：昆山 / 上海 · e.g. Kunshan / Shanghai")
    service_choice = st.radio(
        "感兴趣的专业服务 / Professional service of interest",
        [
            "Professional Imaging · 专业成像",
            "Biomarker Testing · 生物标志物检测",
        ],
        horizontal=True,
    )
    locations_file = DATA_DIR / "partner_locations.csv"
    services_file = DATA_DIR / "testing_services.csv"
    loc_df = pd.read_csv(locations_file) if locations_file.exists() else pd.DataFrame()
    svc_df = pd.read_csv(services_file) if services_file.exists() else pd.DataFrame()

    if not loc_df.empty and "city" in loc_df.columns:
        found = loc_df[loc_df["city"].astype(str).str.contains(city, case=False, na=False)] if city else loc_df
        if not found.empty:
            st.markdown("**已核实门店 / Verified partner locations**")
            st.dataframe(found, use_container_width=True, hide_index=True)
        else:
            st.info("当前数据表中没有匹配城市的已核实门店。 / No verified partner location matches this city in the current data.")
    else:
        st.info("尚未配置官方核实的门店数据。请在 data/partner_locations.csv 中导入真实合作门店。 / No officially verified store data has been configured. Add confirmed partners to data/partner_locations.csv.")

    if not svc_df.empty:
        st.markdown("**已核实项目与价格 / Verified services & pricing**")
        st.dataframe(svc_df, use_container_width=True, hide_index=True)
    else:
        st.info("尚未配置官方项目价格。请在 data/testing_services.csv 中导入真实收费信息。 / Official service pricing is not configured. Add verified prices to data/testing_services.csv.")

    if st.button("记录专业检测兴趣 / Register Professional Testing Interest"):
        st.session_state["testing_interest"] = {
            "city": city,
            "service": service_choice,
            "date": str(date.today()),
        }
        st.success("已在当前会话记录兴趣。实际预约需接入官方门店或预约系统。 / Interest recorded for this session. Actual booking requires an official store or booking-system integration.")

    st.divider()
    st.subheader("D. 反馈闭环 / Feedback Loop")
    st.markdown(
        """
        <div class="soft-card">
          <b>新照片 + 新症状 + 产品使用记录 → 重新运行 2、3A、3B → 更新第 4 步建议。</b><br>
          <span class="mini-en">New photos + new symptoms + product-use records → rerun Steps 2, 3A and 3B → update Step 4 recommendations.</span>
          <hr style="border:0;border-top:1px solid #e8edf2;margin:.75rem 0">
          正式部署时，应使用用户账户、加密数据库、明确同意、数据导出与删除机制及权限隔离，不应让不同用户共享公开的本地会话数据。
          <span class="mini-en">For production, use authenticated accounts, an encrypted database, informed consent, data export/deletion controls and user-level access isolation. Do not share session data across users.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="footer">
      <b>SkinMatch AI 3.0</b> · Bilingual Innovation Prototype · 中英双语创新原型<br>
      Product formulas vary by country and may change. Always verify the current local package label and official product information.<br>
      不同国家和地区的产品配方可能不同并随时间变化，请以当地最新包装标签及官方产品信息为准。
    </div>
    """,
    unsafe_allow_html=True,
)
