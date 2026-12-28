PRODUCTS = [
    {
        "id": "lrp_adapalene",
        "name": "La Roche-Posay Effaclar Adapalene Gel",
        "type": "活性祛痘产品 · 外用维 A 类",
        "ingredient_note": "Adapalene 0.1%（以当地包装标签为准）",
        "role": "用于痤疮管理的活性产品候选；不是基础保湿产品。",
        "caution": "可能出现干燥、脱屑、刺激。孕期/备孕、哺乳或有特殊皮肤情况时，先咨询医疗专业人员；遵循当地标签。",
        "active": True,
        "tags": ["acne", "comedones"],
    },
    {
        "id": "cerave_bha_cleanser",
        "name": "CeraVe Acne Control Cleanser",
        "type": "活性清洁产品 · 水杨酸",
        "ingredient_note": "常见美国版本含 2% Salicylic Acid；不同市场配方需核对标签。",
        "role": "用于痤疮/粉刺管理的清洁产品候选。",
        "caution": "可能引起干燥或刺激；与其他酸类/祛痘活性产品叠加时需谨慎。",
        "active": True,
        "tags": ["acne", "comedones", "oily"],
    },
    {
        "id": "cerave_bpo_cleanser",
        "name": "CeraVe Acne Foaming Cream Cleanser",
        "type": "活性清洁产品 · 过氧化苯甲酰",
        "ingredient_note": "常见美国版本含 4% Benzoyl Peroxide；不同市场配方需核对标签。",
        "role": "用于痤疮管理的清洁产品候选。",
        "caution": "可能引起干燥、刺激；可能漂白织物；避免与其他刺激性活性产品自行叠加。",
        "active": True,
        "tags": ["acne", "inflammatory_acne"],
    },
    {
        "id": "cerave_hydrating_cleanser",
        "name": "CeraVe Hydrating Facial Cleanser",
        "type": "基础护理 · 温和清洁",
        "ingredient_note": "常见配方含神经酰胺和透明质酸等保湿相关成分；请核对当地包装。",
        "role": "温和清洁候选，不是祛痘药物。",
        "caution": "个体仍可能对任何配方成分不适；以实际产品标签为准。",
        "active": False,
        "tags": ["dry", "sensitive", "support"],
    },
    {
        "id": "cerave_pm_lotion",
        "name": "CeraVe PM Facial Moisturizing Lotion",
        "type": "基础护理 · 保湿",
        "ingredient_note": "常见配方含神经酰胺、烟酰胺和透明质酸等；请核对当地包装。",
        "role": "基础保湿候选，可作为护肤方案中的支持步骤。",
        "caution": "不用于替代痤疮治疗；如使用后出现持续不适，应停止自行尝试并寻求专业意见。",
        "active": False,
        "tags": ["dry", "sensitive", "support"],
    },
]


def product_by_id(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product
    return None


def _normalise(value):
    return str(value).strip().lower()


def _original_recommendation_ids(original_ai):
    raw = original_ai.get("recommended_products", []) if isinstance(original_ai, dict) else []
    if isinstance(raw, str):
        raw = [x.strip() for x in raw.split(",") if x.strip()]
    names = {_normalise(x) for x in raw if x}
    matched = []
    for p in PRODUCTS:
        if _normalise(p["name"]) in names or any(
            _normalise(alias) in names
            for alias in p.get("aliases", [])
        ):
            matched.append(p["id"])
    return matched


def match_products(concerns, skin_type, current_products, tolerance, efficacy, original_ai=None):
    original_ai = original_ai or {}
    current_set = {_normalise(x) for x in current_products}
    current_active = [
        p for p in PRODUCTS
        if p["active"] and _normalise(p["name"]) in current_set
    ]
    original_ids = _original_recommendation_ids(original_ai)

    risk = tolerance.get("level", "LOW")
    urgent = tolerance.get("urgent", False)
    acne_concern = any(x in concerns for x in ["痤疮/粉刺", "黑头/闭口"])
    sensitivity_concern = (
        skin_type in ["干性", "敏感倾向"]
        or any(x in concerns for x in ["干燥/紧绷", "脱皮", "敏感/刺痛"])
    )

    candidates = []
    safety_message = ""
    active_note = ""

    # Supportive products remain available as non-treatment candidates.
    supportive = ["cerave_hydrating_cleanser", "cerave_pm_lotion"]

    if urgent or risk == "HIGH":
        safety_message = (
            "耐受性筛查提示高风险或严重警示表现。本次不自动推荐新增祛痘活性产品；"
            "优先寻求专业评估。基础护理候选也需以个人实际耐受情况为准。"
        )
        selected_ids = supportive
        active_note = "高风险状态下不自动增加 adapalene、BHA 或 BPO。"
    elif risk == "MODERATE":
        safety_message = (
            "存在中度刺激信号。先核对现有产品暴露和使用方式，暂不自动加入新的活性产品。"
        )
        selected_ids = supportive
        active_note = "在症状稳定前，不建议由算法自动叠加新的活性成分。"
    else:
        selected_ids = []
        if acne_concern:
            if current_active:
                active_note = (
                    "用户已记录正在使用活性祛痘产品：" +
                    "、".join(p["name"] for p in current_active) +
                    "。系统不会自动再叠加另一种活性产品。"
                )
                # Preserve original AI supportive recommendations, but do not add a second active.
                selected_ids.extend([x for x in original_ids if not product_by_id(x)["active"]])
            else:
                # Keep the original AI's active recommendation first when it maps to this catalogue.
                active_options = [
                    "lrp_adapalene",
                    "cerave_bha_cleanser",
                    "cerave_bpo_cleanser",
                ]
                preferred = next((x for x in original_ids if x in active_options), None)
                selected_ids.append(preferred or active_options[0])
                selected_ids.extend([x for x in original_ids if not product_by_id(x)["active"]])
                active_note = (
                    "仅展示一个活性产品候选，不代表处方或自动用药建议。"
                    "不要同时开始多种祛痘活性产品；实际选择应结合既往使用、当地标签和专业建议。"
                )
        else:
            selected_ids.extend(original_ids)
        if sensitivity_concern or not acne_concern:
            selected_ids.extend(supportive)
        else:
            selected_ids.extend(supportive)

    # Remove duplicates, preserve order.
    seen = set()
    selected_ids = [x for x in selected_ids if not (x in seen or seen.add(x))]

    products = []
    for pid in selected_ids:
        p = product_by_id(pid)
        if not p:
            continue
        if p["active"]:
            if risk != "LOW":
                continue
            reason = "作为痤疮管理候选；需结合原有 AI 结果、既往使用和耐受情况进一步确认。"
            if pid in original_ids:
                reason = "与导入的原有 AI 推荐结果一致，并通过当前规则筛选；仍需核对实际适用性。"
            status = "候选 · 非处方"
        else:
            reason = "作为温和清洁/基础保湿支持候选，不替代痤疮治疗。"
            status = "支持性护理候选"
        products.append({
            "product_id": pid,
            "reason": reason,
            "status": status,
        })

    if not products:
        products = [{
            "product_id": "cerave_hydrating_cleanser",
            "reason": "仅展示基础清洁候选；若仍不适，请寻求专业评估。",
            "status": "支持性护理候选",
        }]

    return {
        "products": products,
        "safety_message": safety_message,
        "active_product_note": active_note,
        "original_recommendation_ids": original_ids,
        "efficacy_plateau": efficacy.get("plateau_label", "数据不足"),
    }
