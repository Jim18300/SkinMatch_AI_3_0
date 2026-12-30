import re, json
from datetime import date
from pathlib import Path
import streamlit as st
import pandas as pd
from skinmatch import database as db
from skinmatch.analysis import analyze, preview, ZONES
from skinmatch.catalog import PRODUCTS, CN, CURRENT_USE_PRODUCTS
from skinmatch.logic import compare

st.set_page_config(
    page_title="SkinMatch 5.1 · 肌肤追踪",
    layout="centered",
    initial_sidebar_state="collapsed",
)
st.markdown(
    """<style>
.block-container{max-width:920px;padding-top:3.6rem;padding-bottom:5rem}
h1,h2,h3{letter-spacing:-.035em}
[data-testid=stMetric]{background:white;border:1px solid #e4dcd6;padding:14px;border-radius:14px}
[data-testid=stMetricValue]{font-size:1.6rem}
.stButton button,.stLinkButton a{min-height:45px;border-radius:12px}
</style><div style="font: 28px Georgia;color:#642537;letter-spacing:2px">SkinMatch <small> / 5.1</small></div>""",
    unsafe_allow_html=True,
)
db.init_db()
s = st.session_state
uid = st.query_params.get("profile", "")
user = db.get_user(uid)
p = user["profile"] if user else {}


def go(page):
    s.page = page
    st.rerun()


def logout():
    s.clear()
    st.query_params.clear()
    st.rerun()


def heading(zh, en):
    st.subheader(zh + " · " + en)


def nextstep(label, page):
    if st.button(label, type="primary", width="stretch"):
        go(page)


if not user or "pro" not in p or s.get("page") == "mode":
    heading("选择记录方式", "Choose your experience")
    st.write("用照片跟踪泛红和痘痘变化。 / Track redness and blemishes over time.")
    name = (
        user["nickname"]
        if user
        else st.text_input("昵称 / Nickname", max_chars=24).strip()
    )
    mode = st.radio(
        "是否使用扫描仪？ / Use a scanner?",
        ["不用，仅照片 / Photos only", "使用 Skin Sensor Pro · 3D 演示 / 3D demo"],
        index=int(p.get("pro", False)),
    )
    if mode.startswith("使用"):
        st.info(
            "可旋转脸模与模拟读数，无硬件连接。 / Interactive face with simulated readings. No device connected."
        )
    st.caption(
        "昵称仅用于演示。收藏专属网址可返回，持链接者可查看档案，请勿分享。 / Demo only. Bookmark your private link. Anyone with it can access your records."
    )
    if st.button(
        "开始 / Start", type="primary", disabled=not name, width="stretch"
    ):
        uid = uid if user else db.create_user(name)
        p["pro"] = mode.startswith("使用")
        db.update_user_profile(uid, p)
        st.query_params["profile"] = uid
        go("add")
    st.stop()
pro = p["pro"]
photos = db.get_photos(uid)
days = {
    r["photo_date"]: r
    for r in photos
    if r["angle"] == "front" and "red" in r["analysis"]
}
pages = {"add": "拍照 / Capture", "report": "报告 / Report"}
if pro:
    pages["scan"] = "脸模 / 3D"
pages.update(care="建议 / Care", history="记录 / History")
page = s.get("page", "add")
if page not in pages:
    page = "add"
st.caption(
    ("专业演示 / Pro demo" if pro else "照片模式 / Photos only")
    + "  ·  商赛原型，非诊断 / Prototype, not diagnostic"
)
with st.expander("个人档案 / Profile · " + user["nickname"]):
    st.warning(
        "仅供演示。服务器存储可能重置，请勿上传敏感照片。 / Demo storage may reset. Avoid sensitive images."
    )
    if st.button("更改模式 / Change mode"):
        go("mode")
    payload = db.export_user_data(uid)
    if not pro:
        payload.pop("scans", None)
    st.download_button(
        "导出档案 / Export records",
        json.dumps(payload, ensure_ascii=False, indent=2),
        "skinmatch.json",
    )
    if st.button("退出 / Sign out"):
        logout()
    if st.checkbox("确认永久删除本档案及照片 / Confirm permanent deletion"):
        if st.button("永久删除 / Delete permanently"):
            db.delete_user_data(uid)
            logout()
cols = st.columns(len(pages))
for col, (key, label) in zip(cols, pages.items()):
    if col.button(
        label,
        key="nav" + key,
        type="primary" if key == page else "secondary",
        width="stretch",
    ):
        go(key)
if page == "add":
    heading("记录今天的肌肤", "Check in")
    st.caption(
        "同一光线、距离和角度，素颜正视镜头。 / Keep lighting and distance consistent. Face forward without filters or makeup."
    )
    src = st.radio(
        "照片来源 / Source", ["上传照片 / Upload", "拍一张 / Camera"], horizontal=True
    )
    if src.startswith("拍"):
        shot = st.camera_input("拍摄正脸 / Take a front photo")
        files = [shot] if shot else []
    else:
        files = st.file_uploader(
            "单张、三角度或多日照片 / Single, three angles or multiple dates",
            ["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
        )
    if len(files) > 30:
        st.warning("每批最多 30 张 / Up to 30 per batch")
        st.stop()
    meta = []
    angles = ["正面 / Front", "左侧 / Left", "右侧 / Right"]
    for i, file in enumerate(files):
        match = re.search(r"(20\d\d)[-_]?(\d\d)[-_]?(\d\d)", file.name)
        try:
            day = date(*map(int, match.groups())) if match else date.today()
        except ValueError:
            day = date.today()
        k = str(file.file_id)
        side = (
            1
            if re.search("left|左", file.name, re.I)
            else 2 if re.search("right|右", file.name, re.I) else 0
        )
        st.text(file.name)
        a, b = st.columns(2)
        dt = a.date_input("拍摄日期 / Date", day, max_value=date.today(), key="dt" + k)
        angle = b.selectbox("角度 / View", angles, index=side, key="ang" + k)
        meta.append((file, str(dt), ["front", "left", "right"][angles.index(angle)]))
    if len(files) == 1 and meta[0][2] == "front":
        try:
            if files[0].size <= 12000000:
                _, quick = analyze(files[0].getvalue())
                st.success(
                    f"即时预览 / Preview · 泛红 / Redness {quick['red']}/100 · 疑似痘点 / Possible spots {quick['spots']}"
                )
        except Exception:
            st.warning("请检查光线、角度和清晰度 / Check lighting, pose and focus")
    st.caption(
        "每天取最后存入的有效正面照比较，侧面照只归档。 / Last valid front image per day for comparison. Side views are archived only."
    )
    opts = CURRENT_USE_PRODUCTS + ["其他 / Other"]
    used = st.multiselect(
        "正在使用 / Current products",
        opts,
        default=[q for q in p.get("current_products", []) if q in opts],
        format_func=lambda q: (
            CN[opts.index(q)] + " · " + q if q in CURRENT_USE_PRODUCTS else q
        ),
    )
    other = (
        st.text_input("其他产品 / Other product", p.get("other_product", ""))
        if opts[-1] in used
        else ""
    )
    sting = st.multiselect("明显刺痛部位（可选） / Stinging areas (optional)", ZONES)
    urgent = st.checkbox(
        "明显肿胀、水疱或剧痛 / Marked swelling, blisters or severe pain"
    )
    if urgent:
        st.error(
            "请及时就医。呼吸困难或喉咙紧缩请立即联系急救。 / Seek prompt care. Call emergency services for breathing difficulty or throat tightness."
        )
    consent = st.checkbox(
        "同意将演示照片和记录存到服务器 / Save demo photos and records on the server"
    )
    if not consent:
        st.caption("勾选存档同意后即可继续 / Allow storage to continue.")
    if st.button(
        "保存并查看分析 / Save & view results",
        type="primary",
        disabled=not (consent and files),
        width="stretch",
    ):
        p.update(current_products=used, other_product=other)
        db.update_user_profile(uid, p)
        errors = []
        saved = []
        dupes = 0
        with st.spinner("正在分析 / Analysing…"):
            for file, dt, angle in meta:
                try:
                    if file.size > 12000000:
                        raise ValueError("超过 12 MB / Over 12 MB")
                    raw, result = analyze(file.getvalue(), angle == "front")
                except Exception as e:
                    errors.append(
                        file.name
                        + " · "
                        + (
                            str(e)
                            if type(e) == ValueError and "/" in str(e)
                            else "无法读取，请重拍 / Cannot read, retake"
                        )
                    )
                    continue
                r = db.save_photo(uid, raw, "photo.jpg", dt, angle, result)
                dupes += int(r["duplicate"])
                if angle == "front":
                    saved.append(dt)
            if saved:
                db.save_feedback(
                    uid,
                    max(saved),
                    dict(sting=sting, urgent=urgent, used=used, other=other),
                )
        s.notes = errors + [
            f"已存入 / Saved {len(meta)-len(errors)-dupes} · 重复 / Duplicates {dupes}"
        ]
        if saved:
            s.target = max(saved)
            go("report")
        go("history")
    st.stop()
for note in s.pop("notes", []):
    st.info(note)
if page == "history":
    heading("照片时间线", "Photo history")
    if days:
        df = pd.DataFrame(
            [
                {
                    "日期 / Date": d,
                    "泛红 / Redness": r["analysis"]["red"],
                    "疑似痘点 / Spots": r["analysis"]["spots"],
                }
                for d, r in days.items()
            ]
        )
        st.dataframe(df, hide_index=True, width="stretch")
        for field in df.columns[1:]:
            st.caption(field)
            st.line_chart(
                df.set_index(df.columns[0])[[field]], height=165, color="#8B2635"
            )
    for r in reversed(photos):
        angle = {
            "front": "正面 / Front",
            "left": "左侧 / Left",
            "right": "右侧 / Right",
        }.get(r["angle"], "其他 / Other")
        with st.expander(r["photo_date"] + " · " + angle + " #" + str(r["photo_id"])):
            if Path(r["stored_path"]).is_file():
                st.image(r["stored_path"], width=260)
            if "red" not in r["analysis"]:
                st.caption(
                    "旧版照片，请重新拍摄以建立新版基线。 / Legacy image. Retake for a new baseline."
                )
    nextstep("新增记录 / New entry", "add")
    st.stop()
if not days:
    st.info("需要一张有效正面照 / A valid front photo is needed")
    nextstep("去拍照 / Add a photo", "add")
    st.stop()
dates = list(days)
target = s.get("target", dates[-1])
end = st.selectbox(
    "报告日期 / Report date",
    dates,
    index=dates.index(target) if target in dates else len(dates) - 1,
)
s.target = end
earlier = [d for d in dates if d < end]
start = st.selectbox("对比日期 / Compare with", earlier) if earlier else end
first, last = days[start], days[end]
a, b = first["analysis"], last["analysis"]
status, delta, level, rate, slow = compare(first, last, days.values())
fb = next((q for q in db.get_feedback(uid) if q["date"] == end), {})
urgent = fb.get("urgent", False)
sting = fb.get("sting", [])
used = fb.get("used", p.get("current_products", []))
if urgent:
    st.error(
        "请及时就医。呼吸困难请立即呼叫急救。 / Seek prompt care. Call emergency services for breathing difficulty."
    )
if status != "ok":
    st.info(
        dict(
            single="已建立基线，再上传另一天的正面照即可比较。 / Baseline set. Add another day to compare.",
            light="光线、色调或距离差异过大，暂不分级。 / Lighting, colour or distance differs. Retake for comparison.",
            repeat="同一照片无法比较 / Identical images cannot show change",
        )[status]
    )
labels = ["未触发 / Below threshold", "轻度 / Mild", "中度 / Moderate", "高度 / High"]
if page == "report":
    heading("照片分析", "Photo analysis")
    c1, c2 = st.columns(2)
    c1.metric("泛红指数 / Redness", f"{b['red']:.1f}/100")
    c2.metric("疑似痘点 / Spots", b["spots"])
    pair = [first, last] if earlier else [last]
    for c, r in zip(st.columns(len(pair)), pair):
        if Path(r["stored_path"]).is_file():
            c.image(
                preview(r["stored_path"], r["analysis"]),
                caption=r["photo_date"],
                width="stretch",
            )
    st.caption(
        "绿圈为疑似红色痘点，可能包含痘印或其他斑点，也会漏检。 / Circles mark possible inflamed spots. Marks may be included and lesions missed."
    )
    table = []
    for i, name in enumerate(ZONES + ["总体 / Overall"]):
        rr, nn = (b["zones"][i], b["counts"][i]) if i < 5 else (b["red"], b["spots"])
        old, n = (a["zones"][i], a["counts"][i]) if i < 5 else (a["red"], a["spots"])
        table.append(
            [
                name,
                old if earlier else "—",
                rr,
                f"{rr-old:+.1f}" if level is not None else "—",
                n if earlier else "—",
                nn,
                f"{nn-n:+d}" if level is not None else "—",
            ]
        )
    st.dataframe(
        pd.DataFrame(
            table,
            columns=[
                "区域 / Zone",
                "原泛红 / Prior",
                "泛红 / Now",
                "差值 / Δ R",
                "原痘点 / Prior N",
                "痘点 / Now N",
                "差值 / Δ N",
            ],
        ).astype(str),
        hide_index=True,
        width="stretch",
    )
    top = ZONES[b["zones"].index(max(b["zones"]))]
    st.write("泛红最高区域 / Highest redness · " + top)
    if level is not None:
        elevated = sum(y - x >= 5 for x, y in zip(a["zones"], b["zones"]))
        st.write(
            [
                "无明显区域上升 / No marked regional increase",
                "局部上升 / Local increase",
                "多区上升 / Widespread increase",
            ][0 if not elevated else 1 if elevated < 3 else 2]
        )
    heading("3A 耐受提醒", "Tolerability")
    st.write(
        labels[level] + f" · {delta:+.1f}"
        if level is not None
        else "待比较 / Pending comparison"
    )
    if sting:
        st.warning("已报告刺痛 / Reported stinging · " + ", ".join(sting))
    heading("3B 祛痘变化", "Blemish trend")
    st.write(
        f"疑似痘点减少率 / Estimated reduction · {rate:.1f}%"
        if rate is not None
        else "暂无可算的减少率 / No valid reduction rate"
    )
    if level == 3:
        st.error(
            "高度提醒，请复核刺激症状，明显或持续不适请及时就医。 / High alert. Check for irritation and seek care for significant or persistent symptoms."
        )
    if slow:
        st.warning("改善有限，请复核护理方案 / Limited change. Review your routine.")
    if slow and level:
        st.warning(
            "泛红增加且痘点改善有限，请优先评估刺激。 / Redness rose with limited improvement. Review irritation first."
        )
    with st.expander("如何判断？ / How it works"):
        st.write(
            "泛红指数来自五区照片颜色。相对所选基线增加 5 / 15 / 25 分时触发轻 / 中 / 高提醒。至少 56 天、3 张不同日期可比照片、起始 ≥5 个疑似痘点且减少不足 20% 才提醒改善有限。"
        )
        st.write(
            "Five-zone colour index. Increases of 5 / 15 / 25 points trigger mild / moderate / high alerts. Limited change requires 56+ days, 3 distinct comparable dates, 5+ initial spots and under 20% reduction."
        )
        st.caption(
            "演示阈值未经临床验证。光线和肤色会影响估算，不能判断屏障损伤或耐药。 / Unvalidated demo rules. Lighting and skin tone affect estimates. Cannot establish barrier damage or drug resistance."
        )
    nextstep(
        "查看脸模 / View 3D face" if pro else "查看建议 / View care",
        "scan" if pro else "care",
    )
elif page == "scan" and pro:
    from skinmatch.sensor import figure

    heading("分区脸模", "Skin Sensor Pro")
    st.caption(
        "拖动旋转。标准脸模上的颜色来自照片五区估算，越红表示指数越高。 / Drag to rotate. Deeper red shows higher photo estimates on a standard mesh."
    )
    st.plotly_chart(
        figure(b["zones"]),
        width="stretch",
        config={"displayModeBar": False, "scrollZoom": False},
    )
    st.caption("标准脸模，非个人三维重建 / Generic mesh, not a personal reconstruction")
    st.write("**设备模拟 / Device simulation**")
    st.info(
        "以下为固定示例，无硬件连接，不参与个人分析。 / Fixed examples only. No connected device. Excluded from assessment."
    )
    values = {
        "水分 / Hydration": "53%",
        "表面酸碱度 / pH": "4.83",
        "纹理 / Texture": "53/100",
        "油脂 / Sebum": "39/100",
    }
    for i, (k, v) in enumerate(values.items()):
        if i % 2 == 0:
            cols = st.columns(2)
        cols[i % 2].metric(k, v)
    nextstep("查看护理建议 / View care", "care")
elif page == "care":
    heading("护理建议", "Care plan")
    st.caption(
        "按所选日期的记录生成，不能代替诊疗。 / Based on the selected date. Not medical advice."
    )
    if used:
        st.text(
            "已记录 / Recorded · "
            + ", ".join(
                (
                    CN[CURRENT_USE_PRODUCTS.index(x)] + " · " + x
                    if x in CURRENT_USE_PRODUCTS
                    else x
                )
                for x in used
            )
        )
    if fb.get("other"):
        st.text("其他 / Other · " + fb["other"])
    if level is not None:
        st.write("泛红提醒 / Redness alert · " + labels[level] + f" ({delta:+.1f})")
    if slow:
        st.info(
            "改善有限并不等于耐药。请复核使用时间和规律性，勿自行加量。 / Limited change does not establish resistance. Review timing and consistency. Do not increase medication on your own."
        )
    choice = None
    if not urgent and level in (0, None) and status in ("ok", "single") and not sting:
        concern = st.selectbox(
            "想了解哪类护理？ / Care interest",
            [
                "当前护理 / Current routine",
                "痘印护理 / Post-acne marks",
                "了解阿达帕林 / Learn about adapalene",
            ],
        )
    else:
        concern = ""
    if urgent or level == 3:
        st.error(
            "暂停产品推荐。若明显不适或持续加重，请及时就医。 / Product suggestions paused. Seek care for significant or worsening symptoms."
        )
    elif sting:
        st.warning(
            "已记录刺痛，先核对刺激来源，持续不适请咨询专业人员。 / Stinging reported. Review potential triggers and seek advice if persistent."
        )
    elif level == 2:
        choice = 6
        st.write(
            "若目前使用 CeraVe Acne Control Cleanser，可考虑改用温和保湿洁面。 / If using CeraVe Acne Control Cleanser, consider a gentler hydrating cleanser."
            if CURRENT_USE_PRODUCTS[0] in used
            else "可了解温和洁面选项。 / Explore gentle cleansing."
        )
    elif level == 1:
        choice = 5
        st.write(
            "关注保湿，查看夜间护理选项。 / Focus on moisturising. Explore evening care."
        )
    elif level is None and status != "single":
        st.write("请先补拍可比照片。 / Retake a comparable photo first.")
    elif slow or len(used) > 1 or fb.get("other") or "其他 / Other" in used:
        st.write(
            "先核对产品成分和使用记录，不自动叠加活性成分。 / Review ingredients and use history before combining products."
        )
    elif concern.startswith("痘印"):
        choice = 4
        st.write("痘印护理资料，仅供了解。 / Information on post-acne marks.")
    elif concern.startswith("了解"):
        choice = 3
        st.warning(
            "仅供查阅药品说明。使用前请咨询专业人员，备孕或孕期避免使用。 / Label information only. Consult a clinician first. Avoid during pregnancy or when planning pregnancy."
        )
    elif used and used[0] in CURRENT_USE_PRODUCTS:
        choice = CURRENT_USE_PRODUCTS.index(used[0])
        st.write(
            "查看当前产品的官方使用说明。 / Review the label for your current product."
        )
    else:
        choice = 6
        st.write(
            "可了解基础清洁，单张照片不足以判断耐受性。 / Explore basic cleansing. One photo cannot establish tolerance."
        )
    if choice is not None:
        item = PRODUCTS[choice]
        with st.container(border=True):
            st.write("**" + CN[choice] + " · " + item["name"] + "**")
            st.link_button(
                "官方产品信息 / Official product details",
                item["url"],
                width="stretch",
            )
        st.caption(
            "请核对本地包装。不要据此自行调整处方。 / Check local labelling. Do not change prescriptions based on this report."
        )
    nextstep("查看历史 / View history", "history")
