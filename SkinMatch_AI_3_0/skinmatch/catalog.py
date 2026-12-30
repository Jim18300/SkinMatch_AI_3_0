"""SkinMatch AI 4.1 product catalogue and conservative matching rules.

The first three products are current-use inputs. The five products below are the
only items that may appear as product recommendations.
"""

INPUT_PRODUCTS = [
    {
        "id": "cerave_acne_control_cleanser",
        "name": "CeraVe Acne Control Cleanser",
        "ingredient_note": "2% 水杨酸 / 2% salicylic acid",
    },
    {
        "id": "cerave_acne_control_gel",
        "name": "CeraVe Acne Control Gel",
        "ingredient_note": "2% 水杨酸；另含甘醇酸、乳酸 / 2% salicylic acid; also contains glycolic and lactic acids",
    },
    {
        "id": "cerave_bpo_cleanser",
        "name": "CeraVe Acne Foaming Cream Cleanser",
        "ingredient_note": "4% 过氧化苯甲酰 / 4% benzoyl peroxide",
    },
]

PRODUCTS = [
    {
        "id": "cerave_acne_control_cleanser",
        "brand": "CeraVe",
        "name": "Acne Control Cleanser",
        "full_name": "CeraVe Acne Control Cleanser",
        "category": "ACNE CLEANSER · 祛痘洁面",
        "active_ingredients": "2% Salicylic Acid",
        "ingredient_note": "2% 水杨酸、神经酰胺、烟酰胺 / 2% salicylic acid, ceramides and niacinamide",
        "role": "清洁型水杨酸产品候选，主要面向油脂、黑头和闭口外观。 / A salicylic-acid cleanser option for oily skin and comedone-prone appearance.",
        "caution": "与其他水杨酸、果酸或祛痘活性产品叠加可能增加干燥刺激；以当地包装说明为准。 / Layering with other acids or acne actives may increase dryness or irritation; follow local labeling.",
        "active": True,
        "active_classes": ["salicylic"],
        "tags": ["comedonal", "oily", "cleanser"],
        "url": "https://www.cerave.com/skincare/cleansers/acne-salicylic-acid-cleanser",
        "image_url": "https://www.cerave.com/-/media/project/loreal/brand-sites/cerave/americas/us/products/acne-salicylic-acid-cleanser/700x875/acnecontrolcleanser_8oz-white_front-700x875-v1.jpg?hash=51F3EAF7C41A69CADC6B2910154CB0D1&rev=f3be31b2c19741328f2ac6c924a79976%3Fw%3D280",
        "image_source": "CeraVe official product image",
    },
    {
        "id": "cerave_acne_control_gel",
        "brand": "CeraVe",
        "name": "Acne Control Gel",
        "full_name": "CeraVe Acne Control Gel",
        "category": "ACNE TREATMENT · 祛痘凝胶",
        "active_ingredients": "2% Salicylic Acid + AHA",
        "ingredient_note": "2% 水杨酸，并含甘醇酸、乳酸 / 2% salicylic acid with glycolic and lactic acids",
        "role": "免洗型祛痘凝胶候选，适合评估粉刺、堵塞毛孔及痘印外观需求。 / A leave-on acne gel option for comedone-prone skin, clogged pores and post-acne appearance.",
        "caution": "含水杨酸及 AHA；不要因短期效果不明显而自行增加频率或与多种酸类叠加。 / Contains salicylic acid and AHAs; do not increase frequency or layer multiple acids on your own.",
        "active": True,
        "active_classes": ["salicylic", "aha"],
        "tags": ["comedonal", "oily", "leave_on"],
        "url": "https://www.cerave.com/skincare/acne/acne-control-gel",
        "image_url": "https://imgcdn.mckesson.com/CumulusWeb/Images/Original_Image/1253466_front.jpg",
        "image_source": "McKesson product image; official product page linked",
    },
    {
        "id": "cerave_bpo_cleanser",
        "brand": "CeraVe",
        "name": "Acne Foaming Cream Cleanser",
        "full_name": "CeraVe Acne Foaming Cream Cleanser",
        "category": "ACNE CLEANSER · 祛痘洁面",
        "active_ingredients": "4% Benzoyl Peroxide",
        "ingredient_note": "4% 过氧化苯甲酰 / 4% benzoyl peroxide; also includes ceramides, hyaluronic acid and niacinamide",
        "role": "过氧化苯甲酰清洁产品候选，主要面向红色、发炎样痘痘。 / A benzoyl-peroxide cleanser option for inflammatory-looking acne.",
        "caution": "可能引起干燥、刺激并漂白织物；与其他祛痘活性产品同时使用前应核对标签并咨询专业人员。 / May cause dryness, irritation and fabric bleaching; review labeling and seek professional advice before combining with other acne actives.",
        "active": True,
        "active_classes": ["benzoyl_peroxide"],
        "tags": ["inflammatory", "cleanser"],
        "url": "https://www.cerave.com/skincare/cleansers/acne-benzoyl-peroxide-cleanser",
        "image_url": "https://luminr.co.ke/cdn/shop/products/CeraveAcneFoamingCreamCleanser_2x_349f4bbd-d6ea-43c2-a05a-65f43fcd03d8.png?v=1675244977&width=1600",
        "image_source": "Retail product image; official product page linked",
    },
    {
        "id": "lrp_adapalene",
        "brand": "La Roche-Posay",
        "name": "Effaclar Adapalene Gel 0.1%",
        "full_name": "La Roche-Posay Effaclar Adapalene Gel 0.1%",
        "category": "ACNE TREATMENT · 外用维 A 类祛痘产品",
        "active_ingredients": "Adapalene 0.1%",
        "ingredient_note": "0.1% 阿达帕林 / 0.1% adapalene (topical retinoid)",
        "role": "阿达帕林祛痘产品候选，适用于评估粉刺、黑头、白头及反复痘痘。 / An adapalene option for blackheads, whiteheads, clogged pores and recurring acne.",
        "caution": "可能出现干燥、脱屑或刺激；孕期/备孕、哺乳或特殊皮肤情况需先咨询医疗专业人员，遵循当地药品标签。 / May cause dryness, peeling or irritation. Seek professional advice for pregnancy, trying to conceive, breastfeeding or special conditions; follow local drug labeling.",
        "active": True,
        "active_classes": ["adapalene", "retinoid"],
        "tags": ["comedonal", "mixed", "leave_on"],
        "url": "https://www.laroche-posay.us/our-products/face/acne-products/effaclar-adapalene-gel-0.1%25-topical-retinoid-for-acne-3606000527553.html",
        "image_url": "https://www.cvs.com/bizcontent/merchandising/productimages/high_res/360600055915.jpg",
        "image_source": "CVS product image; official product page linked",
    },
    {
        "id": "lrp_effaclar_az",
        "brand": "La Roche-Posay",
        "name": "Effaclar A.Z. Gel",
        "full_name": "La Roche-Posay Effaclar A.Z. Gel Azelaic Acid Acne Treatment",
        "category": "ACNE TREATMENT · 壬二酸复合祛痘凝胶",
        "active_ingredients": "Azelaic Acid + 1.2% Salicylic Acid",
        "ingredient_note": "壬二酸 + 1.2% 水杨酸 / azelaic acid + 1.2% salicylic acid",
        "role": "复合型祛痘凝胶候选，可评估反复痘痘及痘后印记外观。 / A combination gel option for recurring blemishes and post-acne marks.",
        "caution": "含 1.2% 水杨酸并含香精；可能引起刺激，不能与其他活性产品自动叠加。 / Contains 1.2% salicylic acid and fragrance; may irritate and should not be automatically layered with other actives.",
        "active": True,
        "active_classes": ["azelaic", "salicylic"],
        "tags": ["mixed", "post_acne", "leave_on"],
        "url": "https://www.laroche-posay.us/our-products/face/acne-products/effaclar-a.z.-gel-azelaic-acid-acne-treatment-3337875920735.html",
        "image_url": "https://www.laroche-posay.ro/-/media/project/loreal/brand-sites/lrp/emea/ro/products/effaclar/effaclar-az-cream/effaclar/3337875920742-1.jpg",
        "image_source": "La Roche-Posay regional product image; US official product page linked",
    },
]

PRODUCT_BY_ID = {p["id"]: p for p in PRODUCTS}
INPUT_BY_ID = {p["id"]: p for p in INPUT_PRODUCTS}


def product_by_id(product_id):
    return PRODUCT_BY_ID.get(product_id)


def analyse_other_product(text):
    """Extract common active-ingredient clues from free text; never infer unknowns as safe."""
    value = (text or "").strip().lower()
    detected = []
    patterns = {
        "adapalene": ["adapalene", "阿达帕林"],
        "retinoid": ["retinoid", "retinol", "维a", "维甲酸", "视黄醇"],
        "benzoyl_peroxide": ["benzoyl peroxide", "过氧化苯甲酰", "bpo"],
        "salicylic": ["salicylic acid", "水杨酸", "bha"],
        "azelaic": ["azelaic acid", "壬二酸"],
        "aha": ["glycolic acid", "lactic acid", "甘醇酸", "乳酸", "果酸"],
    }
    for ingredient_class, aliases in patterns.items():
        if any(alias in value for alias in aliases):
            detected.append(ingredient_class)
    display_names = {
        "adapalene": "阿达帕林 / Adapalene",
        "retinoid": "维 A 类成分 / Retinoid",
        "benzoyl_peroxide": "过氧化苯甲酰 / Benzoyl peroxide",
        "salicylic": "水杨酸 / Salicylic acid",
        "azelaic": "壬二酸 / Azelaic acid",
        "aha": "果酸类 / AHA",
    }
    unique = sorted(set(detected))
    return {
        "text": text or "",
        "active_classes": unique,
        "detected_ingredients": [display_names[x] for x in unique],
        "unknown_active": bool(value) and not unique,
    }


def _choose_candidate(pattern, excluded_classes, excluded_ids):
    priorities = {
        "INFLAMMATORY_DOMINANT": ["cerave_bpo_cleanser", "lrp_adapalene", "lrp_effaclar_az", "cerave_acne_control_cleanser", "cerave_acne_control_gel"],
        "COMEDONE_LIKE_DOMINANT": ["lrp_adapalene", "cerave_acne_control_gel", "cerave_acne_control_cleanser", "lrp_effaclar_az", "cerave_bpo_cleanser"],
        "MIXED": ["lrp_adapalene", "cerave_bpo_cleanser", "lrp_effaclar_az", "cerave_acne_control_gel", "cerave_acne_control_cleanser"],
        "NO_CLEAR_CANDIDATES": ["cerave_acne_control_cleanser", "lrp_adapalene", "cerave_bpo_cleanser", "lrp_effaclar_az", "cerave_acne_control_gel"],
        "UNKNOWN": ["cerave_acne_control_cleanser", "lrp_adapalene", "cerave_bpo_cleanser", "lrp_effaclar_az", "cerave_acne_control_gel"],
    }
    for pid in priorities.get(pattern, priorities["UNKNOWN"]):
        p = product_by_id(pid)
        if not p or pid in excluded_ids:
            continue
        if set(p["active_classes"]) & set(excluded_classes):
            continue
        return pid
    return None


def match_products(current_product_ids, other_product_text, tolerance, efficacy, acne_metrics=None, other_profile=None):
    """Return recommendations exclusively from the five-product catalogue.

    The engine never escalates dosage and does not automatically combine acne actives.
    """
    current_product_ids = [pid for pid in (current_product_ids or []) if pid in PRODUCT_BY_ID]
    other_profile = other_profile or analyse_other_product(other_product_text)
    acne_metrics = acne_metrics or {}
    risk = tolerance.get("level", "INSUFFICIENT")
    stinging = bool(tolerance.get("stinging", False))
    current_active = [product_by_id(pid) for pid in current_product_ids if product_by_id(pid) and product_by_id(pid)["active"]]
    current_classes = {c for p in current_active for c in p["active_classes"]}
    other_classes = set(other_profile.get("active_classes", []))
    unknown_other = bool(other_profile.get("unknown_active", False))
    if other_product_text and not other_classes:
        unknown_other = True
    current_ids = set(current_product_ids)
    pattern = acne_metrics.get("acne_pattern", "UNKNOWN")
    efficacy_status = efficacy.get("status", "INSUFFICIENT")
    adequate_trial = bool(efficacy.get("adequate_trial", False))

    recommendation_id = None
    recommendation_type = "WAIT"
    safety_message = ""
    rationale = ""

    if risk in {"HIGH", "MONITOR", "URGENT", "INSUFFICIENT"} or stinging:
        recommendation_type = "HOLD"
        safety_message = "目前有需要关注的刺激信号，暂不自动新增或叠加祛痘活性产品。先复核现有产品；症状持续或加重时寻求皮肤科意见。 / Irritation signals need attention. No new acne active is recommended automatically; review current use and seek dermatology advice if symptoms persist or worsen."
        rationale = "耐受性结果优先于疗效调整。 / Tolerability takes priority over efficacy escalation."
    elif unknown_other:
        recommendation_type = "VERIFY"
        safety_message = "你填写的其他产品尚无法确认活性成分。请先核对包装成分，避免与推荐产品发生重复或刺激性叠加。 / The active ingredients in your other product could not be verified. Check the package before considering another active."
        rationale = "成分未知时，不自动增加新的祛痘活性产品。 / Unknown ingredients block automatic addition of another acne active."
    elif len(current_active) + (1 if other_classes else 0) >= 2:
        recommendation_type = "REVIEW"
        safety_message = "当前记录显示同时使用多种祛痘活性成分。系统不会继续叠加；建议先由专业人员复核现有组合。 / Multiple acne actives are already recorded. The system will not layer another one; have the current combination reviewed."
        rationale = "优先评估现有组合，而不是继续增加产品。 / Review the current combination rather than adding more products."
    elif efficacy_status == "IMPROVING":
        recommendation_type = "MAINTAIN"
        rationale = "照片追踪显示可见痘痘候选点有下降趋势；暂不建议仅为追求更快效果而更换或叠加活性产品。 / Visible spot candidates are trending down; do not switch or layer actives simply to seek faster results."
    elif efficacy_status in {"NO_RESPONSE", "PLATEAU", "WORSENING"} and adequate_trial:
        excluded = current_classes | other_classes
        recommendation_id = _choose_candidate(pattern, excluded, current_ids)
        if recommendation_id:
            current_washoff = len(current_active) == 1 and current_active[0]["id"] in {"cerave_acne_control_cleanser", "cerave_bpo_cleanser"}
            candidate_is_leave_on = recommendation_id in {"cerave_acne_control_gel", "lrp_adapalene", "lrp_effaclar_az"}
            if current_washoff and candidate_is_leave_on:
                recommendation_type = "ADD_ON_REVIEW"
                rationale = "在足够观察期内，照片显示改善不明显。由于当前记录的是清洁型祛痘产品，系统提供一个不同活性方向的免洗型候选，供与专业人员讨论是否需要增加治疗步骤；不是自动叠加指令。 / Photos show limited improvement over an adequate observation period. Since the current product is a wash-off cleanser, one different leave-on option is shown for discussion about a possible additional treatment step; this is not an instruction to layer products automatically."
            else:
                recommendation_type = "SWITCH_REVIEW"
                rationale = "在足够观察期内，照片显示改善不明显或趋势变差。系统给出五款目录中的一个替代候选，作为与专业人员讨论的方向；不是自动处方。 / Photos show limited improvement or worsening over an adequate observation period. One alternative from the five-product catalogue is shown for discussion with a professional, not as an automatic prescription."
        else:
            recommendation_type = "REVIEW"
            safety_message = "五款目录中没有能避开当前活性成分重复的合适替代项。请先寻求专业评估，不要自行叠加或加量。 / No suitable alternative in the five-product catalogue avoids the current active ingredients. Seek professional review; do not self-layer or increase dosage."
    elif efficacy_status == "WORSENING":
        recommendation_type = "EARLY_REVIEW"
        safety_message = "痘痘候选点有增加趋势，但观察时间尚不足以判断治疗失败。若明显加重、疼痛或留疤，请尽早咨询皮肤科。 / Visible spot candidates are increasing, but the observation period is too short to judge treatment failure. Seek dermatology advice if acne worsens, becomes painful or scars."
    elif current_active:
        recommendation_type = "MAINTAIN"
        rationale = "目前尚无足够疗效证据支持更换或增加活性产品。先按当地产品标签或专业建议使用，并继续追踪。 / There is not enough efficacy evidence to switch or add an active. Follow local labeling or professional advice and continue tracking."
    else:
        excluded = current_classes | other_classes
        recommendation_id = _choose_candidate(pattern, excluded, current_ids)
        recommendation_type = "START_CANDIDATE" if recommendation_id else "REVIEW"
        rationale = "根据照片中可见痘痘候选点的外观分布，提供五款目录中的一个初始候选；实际选择需核对当地标签和个人情况。 / Based on the visible spot-candidate pattern, one initial option from the five-product catalogue is shown; verify local labeling and personal suitability."

    rows = []
    # Current products are displayed only as current-use context, not as new recommendations.
    for pid in current_product_ids:
        p = product_by_id(pid)
        rows.append({"product_id": pid, "status": "当前使用 / Currently using", "reason": "你在第一步选择了这款产品，系统会把它作为后续追踪对象。 / Selected as a current product and retained for follow-up tracking."})
    if recommendation_id:
        if recommendation_type == "SWITCH_REVIEW":
            candidate_status = "替代候选 / Potential alternative"
        elif recommendation_type == "ADD_ON_REVIEW":
            candidate_status = "增加步骤候选 / Potential add-on step"
        else:
            candidate_status = "初始候选 / Initial candidate"
        rows.append({"product_id": recommendation_id, "status": candidate_status, "reason": rationale})
    return {
        "products": rows,
        "recommendation_id": recommendation_id,
        "recommendation_type": recommendation_type,
        "safety_message": safety_message,
        "rationale": rationale,
        "efficacy_status": efficacy_status,
        "current_product_ids": current_product_ids,
        "other_product_text": other_product_text or "",
        "other_active_classes": sorted(other_classes),
        "allowed_recommendation_ids": [p["id"] for p in PRODUCTS],
    }
