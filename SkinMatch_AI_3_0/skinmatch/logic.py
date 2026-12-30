from datetime import date

from skinmatch.catalog import PRODUCTS


def evaluate_tolerance(feedback, sensor_readings=None):
    feedback = feedback or {}
    sensor_readings = sensor_readings or {}
    redness = int(feedback.get("redness", 0) or 0)
    dryness = int(feedback.get("dryness", 0) or 0)
    stinging = int(feedback.get("stinging", 0) or 0)
    peeling = int(feedback.get("peeling", 0) or 0)
    itching = int(feedback.get("itching", 0) or 0)
    symptom_score = redness + dryness + (stinging * 2) + peeling + itching
    urgent = any([
        feedback.get("breathing_issue", False),
        feedback.get("severe_swelling", False),
        feedback.get("blistering", False),
        feedback.get("severe_pain", False),
    ])
    sensor_flags = []
    hydration = sensor_readings.get("hydration_pct")
    surface_ph = sensor_readings.get("surface_ph")
    sensor_redness = sensor_readings.get("redness_index")
    temperature = sensor_readings.get("temperature_c")
    texture = sensor_readings.get("texture_index")
    if hydration is not None and float(hydration) < 35:
        sensor_flags.append("模拟水分指数偏低")
    if surface_ph is not None and not (4.5 <= float(surface_ph) <= 6.2):
        sensor_flags.append("模拟表面 pH 偏离演示观察区间")
    if sensor_redness is not None and float(sensor_redness) > 40:
        sensor_flags.append("模拟泛红信号偏高")
    if temperature is not None and float(temperature) > 35.2:
        sensor_flags.append("模拟表面温度偏高")
    if texture is not None and float(texture) > 60:
        sensor_flags.append("模拟表面纹理指数偏高")

    if urgent:
        level = "URGENT REVIEW"
    elif symptom_score >= 9 or (symptom_score >= 6 and len(sensor_flags) >= 2):
        level = "HIGH"
    elif symptom_score >= 4 or len(sensor_flags) >= 2:
        level = "MODERATE"
    else:
        level = "LOW"

    reasons = [
        f"用户反馈：泛红 {redness}/3、干燥 {dryness}/3、刺痛 {stinging}/3、脱皮 {peeling}/3、瘙痒 {itching}/3。",
        f"症状演示评分：{symptom_score}/15。",
    ]
    if sensor_flags:
        reasons.append("Skin Sensor Pro 辅助信号：" + "；".join(sensor_flags) + "。")
    else:
        reasons.append("当前模拟传感器数据未触发额外观察标记；这不等于证明皮肤没有刺激。")
    if feedback.get("onset"):
        reasons.append(f"症状与产品使用时间关系：{feedback['onset']}。")
    if feedback.get("current_products"):
        reasons.append("当前产品记录：" + "、".join(feedback["current_products"]) + "。")

    if urgent:
        actions = [
            "停止依赖本系统进行产品决策，优先寻求及时医疗专业评估。",
            "如出现呼吸困难、喉咙紧缩或全身严重过敏表现，应立即联系当地急救服务。",
            "本系统不会自动推荐新的祛痘活性产品。",
        ]
    elif level == "HIGH":
        actions = [
            "暂不新增或叠加祛痘活性成分；核对现有产品和症状时间关系。",
            "如症状明显、持续或加重，联系皮肤科/医疗专业人员。",
            "在风险解除前，系统暂停新的活性产品匹配。",
        ]
    elif level == "MODERATE":
        actions = [
            "先观察症状并核对使用频率、叠加成分和近期新增产品。",
            "暂不由算法自动引入另一种活性成分；必要时咨询专业人员。",
            "继续记录照片和症状，确认变化是否持续。",
        ]
    else:
        actions = [
            "当前反馈未显示明显高风险信号，但不能证明某款产品一定适合。",
            "按照当地产品标签和专业建议使用，逐一引入新产品并持续记录。",
            "如出现持续刺激、明显肿胀或症状恶化，重新评估并寻求专业意见。",
        ]
    return {
        "score": symptom_score, "level": level, "urgent": urgent,
        "sensor_flags": sensor_flags, "reasons": reasons, "actions": actions,
        "note": "Transparent prototype rules only; not a validated clinical scale.",
    }


def _parse_date(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except Exception:
        return None


def calculate_efficacy(feedback_records, baseline_count=0):
    rows = sorted(
        [r for r in (feedback_records or []) if r.get("lesion_count") is not None],
        key=lambda r: r.get("date", ""),
    )
    if len(rows) < 2:
        return {
            "improvement": None, "improvement_label": "数据不足",
            "weeks_label": "至少需要两次记录", "plateau_label": "数据不足",
            "plateau": False, "worsening": False,
            "reasons": ["至少需要两个不同日期的用户确认皮损数量，才能比较变化。"],
            "actions": ["先建立基准记录；不要把单次照片或单次数量当作疗效结论。"],
            "weeks": 0.0,
        }
    baseline = int(baseline_count) if int(baseline_count or 0) > 0 else int(rows[0]["lesion_count"])
    current = int(rows[-1]["lesion_count"])
    first_date, last_date = _parse_date(rows[0].get("date")), _parse_date(rows[-1].get("date"))
    weeks = max(0.0, (last_date-first_date).days/7.0) if first_date and last_date else 0.0
    improvement = (baseline-current)/baseline*100.0 if baseline > 0 else None
    improvement_label = f"{improvement:.1f}%" if improvement is not None else "缺少基准值"
    plateau, plateau_label = False, "尚无明显平台期信号"
    counts = [int(r["lesion_count"]) for r in rows[-3:]]
    if len(counts) >= 3:
        changes = [counts[i]-counts[i+1] for i in range(2)]
        if all(0 <= x <= 1 for x in changes):
            plateau, plateau_label = True, "可能出现平台期"
    worsening = current > int(rows[-2]["lesion_count"])
    if worsening:
        plateau_label = "近期数量上升，需复核"
    elif len(rows) < 3:
        plateau_label = "数据不足（至少三次记录）"
    reasons = [
        f"基准皮损数量：{baseline}；最新用户确认数量：{current}。",
        f"观察时间约 {weeks:.1f} 周；改善率仅按用户录入数量计算。",
        "平台期提示需要连续记录支持，不代表药物耐药或生物学耐药。",
    ]
    if rows[-1].get("adherence"):
        reasons.append(f"最近一次依从性记录：{rows[-1]['adherence']}。")
    actions = [
        "先核对依从性、产品使用时间、使用方式和是否有新产品加入。",
        "若记录时间不足或使用不规律，先完善观察，不要仅凭改善变慢自动换产品。",
        "不要自动增加用量或叠加多种活性成分；持续无改善或明显恶化时寻求专业评估。",
    ]
    return {
        "improvement": improvement, "improvement_label": improvement_label,
        "weeks": weeks, "weeks_label": f"{weeks:.1f} 周",
        "plateau_label": plateau_label, "plateau": plateau, "worsening": worsening,
        "reasons": reasons, "actions": actions, "record_count": len(rows),
    }


def recommend_product(profile, tolerance, efficacy):
    profile, tolerance, efficacy = profile or {}, tolerance or {"level": "LOW"}, efficacy or {}
    current_names = profile.get("current_products", []) or []
    current_ids = [p["id"] for p in PRODUCTS if p["name"] in current_names]
    pattern = profile.get("acne_pattern", "混合型")
    unknown_other = bool(str(profile.get("other_product", "")).strip())
    pregnancy_caution = bool(profile.get("pregnancy_caution", False))
    use_frequency = profile.get("use_frequency", "不确定")
    observed_weeks = float(efficacy.get("weeks", 0) or 0)
    enough_time = observed_weeks >= 8
    regular_use = use_frequency == "基本按计划使用"

    if tolerance.get("urgent") or tolerance.get("level") in ["HIGH", "URGENT REVIEW"]:
        return {
            "status": "HOLD", "headline": "暂停新的活性产品匹配 · Tolerance first",
            "explanation": "当前耐受性信号优先级高于痤疮改善目标。系统不会自动推荐新的活性成分。",
            "primary": None, "alternative": None,
            "warnings": ["请按产品标签和专业意见处理现有方案；严重或持续症状应寻求医疗评估。"],
        }
    if tolerance.get("level") == "MODERATE":
        return {
            "status": "HOLD", "headline": "先稳定耐受性，再讨论产品调整",
            "explanation": "存在中度刺激信号。SkinMatch AI 暂不建议新增或叠加活性产品，先观察并核对现有方案。",
            "primary": None, "alternative": None,
            "warnings": ["传感器信号是模拟辅助数据，不是屏障损伤诊断。"],
        }
    if unknown_other:
        return {
            "status": "HOLD", "headline": "成分信息待确认 · 暂缓新增活性成分",
            "explanation": "你记录了其他产品，但系统无法确认其全部活性成分。为避免重复或叠加，暂不推荐新的活性产品。",
            "primary": None, "alternative": None,
            "warnings": ["请先核对其他产品的完整成分表或咨询专业人员。"],
        }
    if len(current_ids) > 1:
        return {
            "status": "HOLD", "headline": "检测到多个当前活性产品 · 先复核方案",
            "explanation": "当前记录包含多款祛痘活性产品。系统不会再增加新的活性产品，也不会自动建议叠加。",
            "primary": None, "alternative": None,
            "warnings": ["请核对实际使用频率、标签和专业建议。"],
        }

    if current_ids:
        current = current_ids[0]
        if (efficacy.get("plateau") or efficacy.get("worsening")) and enough_time and regular_use:
            alternatives = {
                "黑头/闭口为主": ["lrp_adapalene", "lrp_az_gel", "cerave_bha_gel", "cerave_bpo_cleanser", "cerave_bha_cleanser"],
                "红色炎性痘为主": ["cerave_bpo_cleanser", "lrp_az_gel", "lrp_adapalene", "cerave_bha_cleanser", "cerave_bha_gel"],
                "痘印/肤色不均为主": ["lrp_az_gel", "lrp_adapalene", "cerave_bha_gel", "cerave_bha_cleanser", "cerave_bpo_cleanser"],
                "混合型": ["lrp_az_gel", "lrp_adapalene", "cerave_bpo_cleanser", "cerave_bha_gel", "cerave_bha_cleanser"],
            }.get(pattern, ["lrp_az_gel", "lrp_adapalene", "cerave_bha_cleanser", "cerave_bpo_cleanser", "cerave_bha_gel"])
            alternative = next((pid for pid in alternatives if pid != current and not (pregnancy_caution and pid == "lrp_adapalene")), None)
            return {
                "status": "REVIEW", "headline": "可能需要重新评估当前方案 · 不是耐药结论",
                "explanation": "观察期已达到演示规则阈值且使用较规律。先排查平台期原因，再把一种不同成分产品作为专业讨论的替代候选，而不是叠加使用。",
                "primary": current,
                "reason": "当前使用产品作为记录中的基准方案保留；系统不会自动提高频率或剂量。",
                "alternative": alternative,
                "alternative_reason": "仅供与专业人员讨论是否替换，不是自动加用建议。",
                "warnings": ["8 周只是原型中的演示阈值，不是适用于所有人的临床规则。"],
            }
        return {
            "status": "MAINTAIN", "headline": "先持续追踪当前方案 · 不自动增加产品",
            "explanation": "当前已有祛痘活性产品记录。若疗效数据不足、观察时间较短或使用不规律，先检查依从性并持续记录。",
            "primary": current,
            "reason": "当前产品作为既有方案记录；本系统不自动加量、不自动叠加另一种活性成分。",
            "alternative": None,
            "warnings": ["若持续无改善、症状加重或出现明显刺激，请寻求专业评估。"],
        }

    if pattern == "黑头/闭口为主":
        chosen = "cerave_bha_cleanser"
    elif pattern == "红色炎性痘为主":
        chosen = "cerave_bpo_cleanser"
    elif pattern == "痘印/肤色不均为主":
        chosen = "lrp_az_gel"
    else:
        chosen = "cerave_bha_cleanser"
    if pregnancy_caution and chosen == "lrp_adapalene":
        chosen = "lrp_az_gel"
    return {
        "status": "RECOMMEND", "headline": "单一产品候选 · 建立个人基准",
        "explanation": "根据当前填写的痤疮表现，展示一个候选产品供进一步核对。它不是处方，也不代表应立即开始使用。",
        "primary": chosen,
        "reason": "该候选与当前填写的痤疮表现较相关；仍需核对既往使用、当地标签和个人耐受情况。",
        "alternative": None,
        "warnings": ["不要同时开始多种活性产品；孕期、备孕、哺乳或有特殊情况时先咨询医疗专业人员。"],
    }


def predict_sensor_trend(scans):
    rows = sorted(scans or [], key=lambda x: x.get("scan_date", ""))
    if len({r.get("scan_date") for r in rows}) < 3:
        return {"status": "INSUFFICIENT", "forecast": [], "alerts": []}
    metrics = [
        ("hydration_pct", "Hydration (%)"), ("surface_ph", "Surface pH"),
        ("texture_index", "Texture index"), ("redness_index", "Redness index"),
        ("sebum_index", "Sebum index"), ("temperature_c", "Surface temperature"),
    ]
    dates = [date.fromisoformat(r["scan_date"]) for r in rows]
    origin = dates[0]
    xs = [(d-origin).days for d in dates]
    forecasts, projected = [], {}
    for key, label in metrics:
        ys = [float(r["readings"].get(key, 0)) for r in rows]
        if len(set(xs)) < 2:
            continue
        xm, ym = sum(xs)/len(xs), sum(ys)/len(ys)
        denom = sum((x-xm)**2 for x in xs)
        slope = sum((x-xm)*(y-ym) for x, y in zip(xs, ys))/denom if denom else 0.0
        estimate = round(ym+slope*(xs[-1]+7-xm), 2)
        projected[key] = estimate
        forecasts.append({"Metric": label, "Latest": round(ys[-1], 2), "7-day trend estimate": estimate, "Daily trend": round(slope, 3)})
    alerts = []
    if projected.get("hydration_pct", 100) < 35:
        alerts.append("演示趋势提示：水分指数可能继续偏低；请结合实际感受和环境观察。")
    if projected.get("redness_index", 0) > 45:
        alerts.append("演示趋势提示：泛红信号可能上升；请结合症状反馈复核。")
    if projected.get("texture_index", 0) > 60:
        alerts.append("演示趋势提示：表面纹理指数可能偏高；不能据此诊断痤疮恶化。")
    return {"status": "READY", "forecast": forecasts, "alerts": alerts}
