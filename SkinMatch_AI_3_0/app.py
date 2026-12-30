import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from skinmatch.analysis import analyze_image_bytes
from skinmatch.cases import load_cases, find_similar_cases
from skinmatch.catalog import PRODUCTS, CURRENT_USE_PRODUCTS, product_by_id
from skinmatch.database import (
    init_db, create_user, get_user, update_user_profile,
    save_photo, get_photos, get_photos_for_date,
    save_scan, get_scans, get_scan_for_date,
    save_feedback, get_feedback, save_assessment,
    get_latest_assessment, export_user_data, delete_user_data,
)
from skinmatch.logic import (
    evaluate_tolerance, calculate_efficacy, recommend_product,
    predict_sensor_trend,
)
from skinmatch.sensor import simulate_sensor_readings, make_3d_face_figure

ROOT = Path(__file__).parent
DATA_DIR = Path(__import__("os").environ.get("SKINMATCH_DATA_DIR", ROOT / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"

st.set_page_config(
    page_title="SkinMatch AI 5.0 | Skin Sensor Pro",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    .stApp {background:#f7f7f5;color:#171717}
    .main .block-container {max-width:1320px;padding-top:1.2rem;padding-bottom:3rem}
    h1,h2,h3 {font-family:'Manrope','DM Sans',sans-serif;letter-spacing:-.025em}
    .hero {padding:1.45rem 1.7rem;border-radius:20px;color:#fff;background:linear-gradient(115deg,#161616 0%,#343434 52%,#6b1d2a 100%);margin-bottom:1rem}
    .hero h1 {color:#fff;margin:0;font-size:2.25rem}
    .hero p {color:#e8e8e8;margin:.35rem 0 0 0}
    .eyebrow {text-transform:uppercase;letter-spacing:.16em;font-size:.72rem;color:#a7a7a7;font-weight:700}
    .sensor-panel {display:flex;align-items:center;gap:1.15rem;padding:1rem 1.15rem;border:1px solid #e5e1dc;border-radius:18px;background:linear-gradient(110deg,#fff,#f4f1ed);margin:.35rem 0 1rem 0}
    .sensor-orb {width:76px;height:76px;flex:0 0 76px;border-radius:50%;background:radial-gradient(circle at 32% 28%,#fff 0%,#e7e7e7 13%,#aab2bc 28%,#424d5a 56%,#101317 76%);box-shadow:inset -8px -9px 17px #0007,inset 5px 5px 12px #fff9,0 8px 20px #0002;position:relative}
    .sensor-orb:after {content:'';position:absolute;inset:10px;border:1px solid #ffffff88;border-radius:50%;box-shadow:0 0 16px #fff8}
    .sensor-panel h3 {margin:0 0 .25rem 0;font-size:1.1rem}
    .sensor-panel p {margin:0;color:#60646a;font-size:.9rem;line-height:1.45}
    .sensor-pill {display:inline-block;border:1px solid #d9d2ca;border-radius:999px;padding:.22rem .62rem;color:#5a2730;background:#fff;font-size:.72rem;font-weight:700;letter-spacing:.04em;margin-bottom:.35rem}
    .soft-card,.product-card,.case-card {border:1px solid #e8e5e1;background:#fff;border-radius:16px;padding:1rem 1.1rem;margin:.5rem 0}
    .muted {color:#6c7076;font-size:.88rem}
    div[data-testid="stMetric"] {background:#fff;border:1px solid #ece8e3;padding:.65rem .8rem;border-radius:13px}
    [data-testid="stSidebar"] {background:#f0eeeb}
    </style>
    """,
    unsafe_allow_html=True,
)


def render_hero():
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">SkinMatch Adaptive AI · Version 5.0</div>
          <h1>SkinMatch AI</h1>
          <p>From skin snapshots to a longitudinal skin profile — powered by the Skin Sensor Pro concept.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sensor_panel(title, description, scan=None, compact=True):
    st.markdown(
        f"""
        <div class="sensor-panel">
          <div class="sensor-orb"></div>
          <div style="flex:1">
            <span class="sensor-pill">SKIN SENSOR PRO · CONCEPT DEVICE</span>
            <h3>{title}</h3><p>{description}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if scan:
        r = scan.get("readings", {})
        metrics = [
            ("Hydration", f'{r.get("hydration_pct", "—")}%'),
            ("Surface pH", str(r.get("surface_ph", "—"))),
            ("Texture", f'{r.get("texture_index", "—")}/100'),
            ("Redness", f'{r.get("redness_index", "—")}/100'),
            ("Sebum", f'{r.get("sebum_index", "—")}/100'),
            ("Temperature", f'{r.get("temperature_c", "—")}°C'),
        ][:4 if compact else 6]
        cols = st.columns(len(metrics))
        for col, (label, value) in zip(cols, metrics):
            col.metric(label, value)


def infer_photo_date(filename, fallback):
    match = re.search(r"(20\d{2})[-_]?([01]\d)[-_]?([0-3]\d)", filename)
    if match:
        try:
            return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
        except ValueError:
            pass
    return fallback


def infer_angle(filename):
    lower = filename.lower()
    if any(x in lower for x in ["left", "左脸", "左侧"]):
        return "left"
    if any(x in lower for x in ["right", "右脸", "右侧"]):
        return "right"
    return "front"


def show_login():
    render_hero()
    st.markdown("## Create your SkinMatch profile")
    st.write("输入昵称即可开始。系统会在当前浏览器中记住个人档案，不需要邮箱、手机号或第三方账号。")
    st.info(
        "昵称档案不是安全身份认证。个人档案通过专属链接标识；不要把登录后的完整链接转发给别人。"
        "公开演示环境请勿上传高度敏感的真实皮肤照片。"
    )
    with st.form("create_profile_form"):
        nickname = st.text_input("Your nickname / 你的昵称", max_chars=24, placeholder="例如：SkinExplorer")
        submitted = st.form_submit_button("Create profile / 创建档案", type="primary", use_container_width=True)
    if submitted:
        if not nickname.strip():
            st.error("请先输入昵称。")
        else:
            uid = create_user(nickname.strip())
            st.query_params["profile"] = uid
            st.rerun()


render_hero()
profile_id = st.query_params.get("profile", "")
user = get_user(profile_id) if profile_id else None
if not user:
    show_login()
    st.stop()

nickname = user["nickname"]
profile = user.get("profile", {}) or {}
photos = get_photos(profile_id)
scans = get_scans(profile_id)
feedbacks = get_feedback(profile_id)
latest_scan = scans[-1] if scans else None
latest_assessment = get_latest_assessment(profile_id)

with st.sidebar:
    st.markdown(f"### Hello, {nickname}")
    st.caption("Your private demo profile")
    st.markdown("---")
    page = st.radio(
        "WORKSPACE",
        [
            "01 · Profile & Photo Archive",
            "02 · Skin Sensor Pro Scan",
            "03A · Tolerance Monitoring",
            "03B · Acne Efficacy Tracking",
            "04 · Adaptive Product Matching",
            "05 · Longitudinal Dashboard",
            "06 · Similar Skin Journeys",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption(f"Archived photos: {len(photos)}")
    st.caption(f"Sensor scans: {len(scans)}")
    st.caption(f"Follow-up records: {len(feedbacks)}")
    if st.button("Switch / log out", use_container_width=True):
        try:
            del st.query_params["profile"]
        except Exception:
            st.query_params.clear()
        st.rerun()
    st.caption("Prototype only · not a medical diagnosis")


if page.startswith("01"):
    st.header("01 · Profile & Photo Archive")
    render_sensor_panel(
        "Personal baseline",
        "Skin Sensor Pro starts with your personal baseline. Photos, product use and later sensor scans are stored on this profile for future comparison.",
        latest_scan,
    )
    skin_types = ["不确定", "油性", "干性", "混合性", "中性", "敏感倾向"]
    acne_patterns = ["混合型", "黑头/闭口为主", "红色炎性痘为主", "痘印/肤色不均为主"]
    with st.form("profile_settings_form"):
        c1, c2 = st.columns(2)
        with c1:
            skin_type = st.selectbox("Skin type / 肤质", skin_types, index=skin_types.index(profile.get("skin_type", "不确定")) if profile.get("skin_type", "不确定") in skin_types else 0)
            acne_pattern = st.selectbox("Main acne pattern / 主要痤疮表现", acne_patterns, index=acne_patterns.index(profile.get("acne_pattern", "混合型")) if profile.get("acne_pattern", "混合型") in acne_patterns else 0)
            current_products = st.multiselect("Currently using (original 3 input products)", CURRENT_USE_PRODUCTS, default=[x for x in profile.get("current_products", []) if x in CURRENT_USE_PRODUCTS])
        with c2:
            product_start = st.date_input("Current routine start date", value=date.fromisoformat(profile["product_start"]) if profile.get("product_start") else date.today())
            use_frequency = st.selectbox("Usage consistency", ["基本按计划使用", "偶尔漏用", "经常漏用/不规律", "已暂停", "不确定"], index=["基本按计划使用", "偶尔漏用", "经常漏用/不规律", "已暂停", "不确定"].index(profile.get("use_frequency", "不确定")) if profile.get("use_frequency", "不确定") in ["基本按计划使用", "偶尔漏用", "经常漏用/不规律", "已暂停", "不确定"] else 4)
            baseline_count = st.number_input("Baseline lesion count (user-confirmed)", min_value=0, max_value=500, value=int(profile.get("baseline_count", 0)))
            pregnancy_caution = st.checkbox("Pregnant / trying to conceive / breastfeeding", value=bool(profile.get("pregnancy_caution", False)))
        other_product = st.text_input("Other product or ingredient (optional)", value=profile.get("other_product", ""), placeholder="未知成分会触发保守筛选")
        save_profile = st.form_submit_button("Save profile settings", type="primary")
    if save_profile:
        profile.update({
            "skin_type": skin_type, "acne_pattern": acne_pattern,
            "current_products": current_products, "product_start": str(product_start),
            "use_frequency": use_frequency, "baseline_count": int(baseline_count),
            "pregnancy_caution": pregnancy_caution, "other_product": other_product.strip(),
        })
        update_user_profile(profile_id, profile)
        st.success("个人资料已保存。")

    st.divider()
    st.subheader("Batch upload · Multi-day photo archive")
    st.write("一次性选择多张不同日期的照片。建议文件名包含日期，例如 `2026-12-01_front.jpg`、`2026-12-03_left.jpg`。系统会自动识别日期和角度，并允许你修改。")
    fallback_date = st.date_input("Fallback date for filenames without a date", value=date.today(), key="photo_fallback_date")
    uploaded = st.file_uploader("Upload multiple photos / 批量上传照片", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True, key="multi_day_photos")
    if uploaded:
        rows = [{"filename": f.name, "photo_date": infer_photo_date(f.name, fallback_date), "angle": infer_angle(f.name)} for f in uploaded]
        meta_df = st.data_editor(
            pd.DataFrame(rows), hide_index=True, use_container_width=True,
            disabled=["filename"],
            column_config={
                "photo_date": st.column_config.DateColumn("Photo date"),
                "angle": st.column_config.SelectboxColumn("Angle", options=["front", "left", "right"]),
            },
            key="photo_batch_metadata",
        )
        consent = st.checkbox("I consent to store these demo photos on the app server for my profile.", key="photo_storage_consent")
        if st.button("Archive all selected photos", type="primary", disabled=not consent):
            saved, skipped = 0, 0
            for f, row in zip(uploaded, meta_df.to_dict("records")):
                photo_date = pd.to_datetime(row["photo_date"]).date().isoformat()
                raw = f.getvalue()
                try:
                    analysis = analyze_image_bytes(raw, image_index=saved + 1)
                except Exception as exc:
                    analysis = {"warnings": [f"Image analysis unavailable: {exc}"], "face_detected": False}
                result = save_photo(profile_id, raw, f.name, photo_date, str(row["angle"]), analysis, upload_dir=UPLOAD_DIR)
                if result.get("duplicate"):
                    skipped += 1
                else:
                    saved += 1
            st.success(f"Archived {saved} photo(s). Skipped {skipped} duplicate(s).")
            st.rerun()

    st.divider()
    st.subheader("Archived photos")
    photos = get_photos(profile_id)
    if photos:
        st.dataframe(pd.DataFrame([{
            "Date": p["photo_date"], "File": p["filename"], "Angle": p["angle"],
            "Face detected": p.get("analysis", {}).get("face_detected", False),
            "Experimental candidates": p.get("analysis", {}).get("spot_candidate_count", "—"),
        } for p in photos]), use_container_width=True, hide_index=True)
        st.caption("照片保存在当前应用服务器的数据目录。公开演示环境不适合存储真实敏感照片。")
    else:
        st.info("还没有照片。你可以一次性上传多天的照片，建立自己的时间线。")

    with st.expander("Optional · Import an existing AI result JSON"):
        original_json = st.file_uploader("Import original AI JSON", type=["json"], key="original_ai_import")
        if original_json and st.button("Save imported AI result"):
            try:
                imported = json.loads(original_json.getvalue().decode("utf-8"))
                profile["original_ai"] = imported if isinstance(imported, dict) else {}
                update_user_profile(profile_id, profile)
                st.success("原有 AI 结果已加入个人档案。")
            except Exception:
                st.error("无法读取 JSON，请检查文件格式。")


elif page.startswith("02"):
    st.header("02 · Skin Sensor Pro Scan")
    st.write("Professional-style home scanning concept / 居家专业级皮肤扫描概念")
    render_sensor_panel(
        "360° spherical sensing core",
        "球形扫描核心以多方向感知为概念，结合 2D 照片、3D 面部曲面示意和多维传感数据，建立个人皮肤数字档案。",
        latest_scan,
        compact=False,
    )
    photo_dates = sorted({p["photo_date"] for p in photos})
    selected_date = st.selectbox("Select scan date / 选择扫描日期", photo_dates, index=len(photo_dates)-1) if photo_dates else st.date_input("Scan date", value=date.today()).isoformat()
    day_photos = get_photos_for_date(profile_id, selected_date)
    if day_photos:
        st.subheader(f"Photo set · {selected_date}")
        image_cols = st.columns(min(3, len(day_photos)))
        for i, p in enumerate(day_photos):
            with image_cols[i % len(image_cols)]:
                if Path(p["stored_path"]).exists():
                    st.image(p["stored_path"], caption=f'{p["angle"]} · {p["filename"]}', use_container_width=True)
                warnings = p.get("analysis", {}).get("warnings", [])
                if warnings:
                    st.caption(" · ".join(warnings[:2]))
    else:
        st.info("该日期没有已归档照片。仍可生成概念扫描数据用于展示，但它不是实际设备测量。")

    st.markdown("### Scan console")
    c1, c2 = st.columns([1, 2])
    with c1:
        st.markdown(
            """
            <div class="soft-card" style="text-align:center;padding:1.5rem">
              <div class="sensor-orb" style="width:118px;height:118px;margin:0 auto 1rem auto"></div>
              <h3>Skin Sensor Pro</h3><p class="muted">Spherical multi-sensor core</p>
              <span class="sensor-pill">DEMO SIMULATION</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        run_scan = st.button("Start Skin Sensor Pro scan / 开始模拟扫描", type="primary", use_container_width=True)
    with c2:
        st.markdown("**Conceptual sensing channels / 概念检测通道**")
        st.write("- Hydration · 水分趋势\n- Surface pH · 皮肤表面 pH\n- Surface relief / texture · 表面凹凸与纹理\n- Sebum · 皮脂信号\n- Surface temperature · 表面温度\n- Redness distribution · 泛红区域分布\n- Acne morphology candidates · 痤疮外观候选区域")
        st.caption("以上是未来设备的设计目标；本原型通过模拟数值展示界面，不连接真实传感器。")
    if run_scan:
        sensor_data = simulate_sensor_readings(profile_id, selected_date, len(day_photos))
        save_scan(profile_id, selected_date, sensor_data)
        st.success("模拟扫描已保存到个人历史记录。")
        st.rerun()

    scan = get_scan_for_date(profile_id, selected_date)
    if scan:
        readings = scan["readings"]
        st.divider()
        st.subheader("3D facial digital twin · 3D 面部数字模型")
        st.plotly_chart(make_3d_face_figure(scan), use_container_width=True, key=f"face_model_{scan['scan_id']}")
        st.caption("这是根据概念传感数据生成的可旋转 3D 曲面示意，不是由单张照片重建的真实医学级 3D 脸模。")
        cols = st.columns(4)
        cols[0].metric("Hydration", f'{readings["hydration_pct"]}%')
        cols[1].metric("Surface pH", readings["surface_ph"])
        cols[2].metric("Texture", f'{readings["texture_index"]}/100')
        cols[3].metric("Sebum", f'{readings["sebum_index"]}/100')
        cols2 = st.columns(3)
        cols2[0].metric("Temperature", f'{readings["temperature_c"]} °C')
        cols2[1].metric("Redness index", f'{readings["redness_index"]}/100')
        cols2[2].metric("Acne candidates", readings["acne_candidate_count"])
        st.subheader("Five facial zones · 五区域数据")
        st.dataframe(pd.DataFrame(scan.get("zones", [])), use_container_width=True, hide_index=True)
        st.warning("DEMO DATA：数值由模拟器生成，只用于展示未来设备的数据结构，不是真实测量或医学结论。")
    else:
        st.info("选择日期后点击 Start Scan，即可生成该日期的 Skin Sensor Pro 概念数据。")


elif page.startswith("03A"):
    st.header("03A · Tolerance Monitoring")
    render_sensor_panel(
        "Sensor-assisted tolerability",
        "Skin Sensor Pro 为耐受性评估提供水分、表面 pH、泛红和温度等辅助信号；用户症状反馈仍然是核心依据。",
        latest_scan,
    )
    st.write("本模块与 3B 疗效分析并列。它重点判断是否出现刺激信号，而不是判断药物是否产生耐药。")
    with st.form("tolerance_form"):
        fdate = st.date_input("Assessment date / 评估日期", value=date.today())
        c1, c2 = st.columns(2)
        with c1:
            redness = st.slider("Redness / 泛红", 0, 3, 0)
            dryness = st.slider("Dryness / 干燥紧绷", 0, 3, 0)
            stinging = st.slider("Stinging or burning / 刺痛灼热", 0, 3, 0)
        with c2:
            peeling = st.slider("Peeling / 脱皮", 0, 3, 0)
            itching = st.slider("Itching / 瘙痒", 0, 3, 0)
            symptom_trend = st.selectbox("Recent symptom trend / 症状趋势", ["不确定", "正在改善", "基本不变", "正在加重"])
        onset = st.selectbox(
            "Relation to product use / 与产品使用的时间关系",
            ["不确定/没有明显关系", "使用后数小时内出现", "开始使用后 1–3 天出现", "连续使用数周后出现", "停用后有所缓解"],
        )
        severe_swelling = st.checkbox("明显面部/眼周肿胀")
        blistering = st.checkbox("水疱、破溃或明显渗液")
        severe_pain = st.checkbox("严重疼痛或快速恶化")
        breathing_issue = st.checkbox("呼吸困难、喉咙紧缩或全身严重过敏表现")
        submitted = st.form_submit_button("Save feedback & assess tolerance / 保存反馈并分析", type="primary")
    if submitted:
        record = {
            "date": fdate.isoformat(),
            "redness": redness, "dryness": dryness, "stinging": stinging,
            "peeling": peeling, "itching": itching,
            "symptom_trend": symptom_trend, "onset": onset,
            "severe_swelling": severe_swelling, "blistering": blistering,
            "severe_pain": severe_pain, "breathing_issue": breathing_issue,
            "current_products": profile.get("current_products", []),
        }
        save_feedback(profile_id, fdate.isoformat(), record)
        scan_for_date = get_scan_for_date(profile_id, fdate.isoformat())
        sensor_readings = scan_for_date.get("readings", {}) if scan_for_date else {}
        result = evaluate_tolerance(record, sensor_readings)
        save_assessment(profile_id, fdate.isoformat(), result)
        st.success("耐受性评估已保存。")

    latest_assessment = get_latest_assessment(profile_id)
    if latest_assessment:
        result = latest_assessment["result"]
        st.divider()
        st.subheader("Tolerance assessment result")
        st.metric("Current tolerance signal / 当前耐受性信号", result["level"])
        st.progress(min(1.0, result["score"] / 15))
        st.write(f"Demo score: **{result['score']}/15** · Sensor watch flags: **{len(result.get('sensor_flags', []))}**")
        st.markdown("**What the system noticed / 分析依据**")
        for item in result.get("reasons", []):
            st.write(f"- {item}")
        st.markdown("**Suggested next step / 下一步建议**")
        for item in result.get("actions", []):
            st.write(f"- {item}")
        if result["level"] in ["HIGH", "URGENT REVIEW"]:
            st.error("高风险或严重警示表现：不要依靠本原型自行调整治疗，请及时寻求医疗专业人员评估；呼吸困难等严重过敏表现应立即寻求急救。")
        st.caption("该规则评分不是经过验证的临床量表。传感器模拟值不能证明某款产品导致了症状。")
    else:
        st.info("填写症状反馈后即可生成第一次耐受性分析。")


elif page.startswith("03B"):
    st.header("03B · Acne Efficacy Tracking")
    render_sensor_panel(
        "3D surface & acne progress",
        "Skin Sensor Pro 的纹理与 3D 曲面变化用于辅助展示皮肤表面变化；痤疮数量仍以用户确认记录为主要基准。",
        latest_scan,
    )
    st.write("先分析疗效是否改善、恶化或进入可能的平台期，再考虑是否需要调整。平台期不等于耐药。")
    with st.form("efficacy_record_form"):
        record_date = st.date_input("Record date / 记录日期", value=date.today())
        lesion_count = st.number_input("Current acne lesion count (user-confirmed) / 当前皮损数量（用户确认）", min_value=0, max_value=500, value=0)
        adherence = st.selectbox("Routine adherence / 使用依从性", ["基本按计划使用", "偶尔漏用", "经常漏用/不规律", "已暂停", "不确定"])
        notes = st.text_area("Notes / 补充说明（可选）", placeholder="例如：最近换了产品、漏用、日晒或旅行等")
        save_efficacy_record = st.form_submit_button("Save efficacy record / 保存疗效记录", type="primary")
    if save_efficacy_record:
        save_feedback(
            profile_id, record_date.isoformat(),
            {
                "date": record_date.isoformat(),
                "lesion_count": int(lesion_count),
                "adherence": adherence,
                "notes": notes,
                "current_products": profile.get("current_products", []),
            },
        )
        st.success("疗效记录已保存。")

    feedbacks = get_feedback(profile_id)
    efficacy = calculate_efficacy(feedbacks, int(profile.get("baseline_count", 0)))
    a, b, c = st.columns(3)
    a.metric("Improvement / 改善率", efficacy["improvement_label"])
    b.metric("Observation / 观察时间", efficacy["weeks_label"])
    c.metric("Plateau / 平台期", efficacy["plateau_label"])
    for reason in efficacy["reasons"]:
        st.write(f"- {reason}")
    valid = [r for r in feedbacks if r.get("lesion_count") is not None]
    if valid:
        st.subheader("User-confirmed acne count trend")
        df = pd.DataFrame(valid)
        df["date"] = pd.to_datetime(df["date"])
        st.line_chart(df.set_index("date")[["lesion_count"]])
        st.dataframe(df[["date", "lesion_count", "adherence", "notes"]], use_container_width=True, hide_index=True)
    if scans:
        sensor_df = pd.DataFrame([
            {
                "date": s["scan_date"],
                "texture_index": s["readings"].get("texture_index"),
                "redness_index": s["readings"].get("redness_index"),
                "hydration_pct": s["readings"].get("hydration_pct"),
            } for s in scans
        ])
        if not sensor_df.empty:
            sensor_df["date"] = pd.to_datetime(sensor_df["date"])
            st.subheader("Skin Sensor Pro trend signals")
            st.line_chart(sensor_df.set_index("date")[["texture_index", "redness_index", "hydration_pct"]])
    st.caption("照片候选数量、纹理指数和用户确认的皮损数量是不同指标，不应混为一谈。图像候选计数不是临床识别，也不能单独证明疗效。")


elif page.startswith("04"):
    st.header("04 · Adaptive Product Matching")
    render_sensor_panel(
        "Sensor-informed product decision",
        "Skin Sensor Pro 数据与耐受性、疗效时间线共同进入决策。系统只在原来的五款产品中筛选，不自动增加用量或叠加多种活性成分。",
        latest_scan,
    )
    feedbacks = get_feedback(profile_id)
    efficacy = calculate_efficacy(feedbacks, int(profile.get("baseline_count", 0)))
    tolerance = latest_assessment["result"] if latest_assessment else evaluate_tolerance(
        feedbacks[-1] if feedbacks else {},
        latest_scan.get("readings", {}) if latest_scan else {},
    )
    decision = recommend_product(profile, tolerance, efficacy)
    if decision["status"] == "HOLD":
        st.error(decision["headline"])
    elif decision["status"] == "MAINTAIN":
        st.success(decision["headline"])
    else:
        st.info(decision["headline"])
    st.write(decision["explanation"])
    if decision.get("primary"):
        p = product_by_id(decision["primary"])
        st.markdown(f"### Primary match · {p['name']}")
        st.write(f"**{p['ingredient_note']}**")
        st.write(decision.get("reason", p["role"]))
        st.caption(p["caution"])
        st.link_button("View official product information", p["url"])
    if decision.get("alternative"):
        alt = product_by_id(decision["alternative"])
        st.markdown(f"### Alternative for review · {alt['name']}")
        st.write(alt["ingredient_note"])
        st.caption(decision.get("alternative_reason", "仅供讨论是否替换，不是自动加用建议。"))
        st.link_button("View alternative product information", alt["url"])
    for warning in decision.get("warnings", []):
        st.warning(warning)

    st.divider()
    st.subheader("Original five-product catalogue / 原来的五款产品")
    st.caption("推荐范围固定为以下五款。具体配方、浓度、销售范围和使用说明以当地包装及官方页面为准。")
    for p in PRODUCTS:
        with st.expander(p["name"]):
            st.write(f"**Type:** {p['type']}")
            st.write(f"**Key ingredient:** {p['ingredient_note']}")
            st.write(p["role"])
            st.caption(p["caution"])
            st.link_button("Official information", p["url"], key=f"product_link_{p['id']}")

    st.divider()
    st.subheader("Similar Skin Journeys · Similarity evidence")
    cases = load_cases()
    matches = find_similar_cases(cases, profile, tolerance.get("level", "LOW"), efficacy.get("plateau_label", "数据不足"))
    for case in matches[:2]:
        st.markdown(f"**{case['title']}**")
        st.write(case["summary"])
        st.write(f"**Key lesson:** {case['lesson']}")
    st.caption("案例库为虚构演示案例，不是欧莱雅内部数据库、真实客户档案或临床成功率。")


elif page.startswith("05"):
    st.header("05 · Longitudinal Dashboard")
    render_sensor_panel(
        "Your personal skin timeline",
        "每次照片和 Skin Sensor Pro 概念扫描都会进入同一条时间线。选择两个日期，查看皮肤状态、3D 曲面和症状变化。",
        latest_scan,
    )
    photos = get_photos(profile_id)
    scans = get_scans(profile_id)
    feedbacks = get_feedback(profile_id)
    all_dates = sorted({p["photo_date"] for p in photos} | {s["scan_date"] for s in scans} | {r["date"] for r in feedbacks})
    if all_dates:
        c1, c2 = st.columns(2)
        with c1:
            earlier = st.selectbox("Baseline date / 基准日期", all_dates, index=0)
        with c2:
            later = st.selectbox("Comparison date / 对比日期", all_dates, index=len(all_dates)-1)
        p1, p2 = get_photos_for_date(profile_id, earlier), get_photos_for_date(profile_id, later)
        s1, s2 = get_scan_for_date(profile_id, earlier), get_scan_for_date(profile_id, later)
        left, right = st.columns(2)
        with left:
            st.subheader(f"Baseline · {earlier}")
            if p1:
                front = next((p for p in p1 if p["angle"] == "front"), p1[0])
                if Path(front["stored_path"]).exists():
                    st.image(front["stored_path"], use_container_width=True)
            if s1:
                st.plotly_chart(make_3d_face_figure(s1), use_container_width=True, key=f"compare_face_{s1['scan_id']}")
        with right:
            st.subheader(f"Latest · {later}")
            if p2:
                front = next((p for p in p2 if p["angle"] == "front"), p2[0])
                if Path(front["stored_path"]).exists():
                    st.image(front["stored_path"], use_container_width=True)
            if s2:
                st.plotly_chart(make_3d_face_figure(s2), use_container_width=True, key=f"compare_face_{s2['scan_id']}")
        if s1 and s2:
            r1, r2 = s1["readings"], s2["readings"]
            compare_rows = []
            for key, label, unit in [
                ("hydration_pct", "Hydration", "%"), ("surface_ph", "Surface pH", ""),
                ("texture_index", "Texture index", "/100"), ("sebum_index", "Sebum index", "/100"),
                ("temperature_c", "Surface temperature", "°C"), ("redness_index", "Redness index", "/100"),
            ]:
                compare_rows.append({
                    "Metric": label, earlier: r1.get(key), later: r2.get(key),
                    "Change": round(float(r2.get(key, 0)) - float(r1.get(key, 0)), 2), "Unit": unit,
                })
            st.subheader("Sensor comparison")
            st.dataframe(pd.DataFrame(compare_rows), use_container_width=True, hide_index=True)
    else:
        st.info("尚无历史数据。先在 Profile 页面批量上传照片，再在 Skin Sensor Pro 页面生成扫描。")

    if scans:
        trend = predict_sensor_trend(scans)
        st.subheader("Predictive skin signals · 趋势预测")
        if trend["status"] == "READY":
            st.caption("基于至少三次模拟扫描的简单线性趋势外推，不是经过验证的机器学习预测或医学预警。")
            st.dataframe(pd.DataFrame(trend["forecast"]), use_container_width=True, hide_index=True)
            for alert in trend.get("alerts", []):
                st.warning(alert)
            if not trend.get("alerts"):
                st.success("当前样本趋势未触发演示规则中的明显提醒。")
        else:
            st.info("至少需要三个不同日期的 Skin Sensor Pro 扫描记录，才能展示趋势外推。")

    st.divider()
    st.subheader("Export or delete your data")
    payload = export_user_data(profile_id)
    st.download_button(
        "Download my profile data (JSON)",
        data=json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"),
        file_name="skinmatch_profile_export.json",
        mime="application/json",
    )
    confirm_delete = st.checkbox("I understand this permanently deletes my profile, photos and records.")
    if st.button("Delete all my SkinMatch data", disabled=not confirm_delete):
        delete_user_data(profile_id, upload_dir=UPLOAD_DIR)
        try:
            del st.query_params["profile"]
        except Exception:
            st.query_params.clear()
        st.success("本演示档案数据已删除。")
        st.rerun()


elif page.startswith("06"):
    st.header("06 · Similar Skin Journeys")
    render_sensor_panel(
        "Case-based learning",
        "Skin Sensor Pro 的多维数据帮助系统寻找相似皮肤变化路径，而不是只根据一张自拍推荐产品。",
        latest_scan,
    )
    st.write("案例匹配参考肤质、痤疮表现、耐受性信号和平台期状态。这里展示的是用于演示算法逻辑的合成案例。")
    cases = load_cases()
    tolerance_level = latest_assessment["result"]["level"] if latest_assessment else "LOW"
    efficacy = calculate_efficacy(get_feedback(profile_id), int(profile.get("baseline_count", 0)))
    matches = find_similar_cases(cases, profile, tolerance_level, efficacy["plateau_label"])
    for case in matches:
        with st.container(border=True):
            st.markdown(f"**{case['title']}**")
            st.caption(f"{case['case_type']} · {case['skin_type']} · {case['acne_pattern']}")
            st.write(case["summary"])
            st.write(f"**Sensor pattern:** {case['sensor_summary']}")
            st.write(f"**Decision path:** {case['decision_path']}")
            st.write(f"**Key lesson:** {case['lesson']}")
    st.warning("案例均为虚构演示数据，不代表欧莱雅内部成功案例、真实用户结果或临床证据。")

st.divider()
st.caption(
    "SkinMatch AI 5.0 is an independent concept prototype. It is not an official L’Oréal product, "
    "medical device, diagnostic service or prescription system. Skin Sensor Pro readings and 3D views are simulated."
)
