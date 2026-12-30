PRODUCTS = [
    {
        "id": "cerave_bha_cleanser",
        "name": "CeraVe Acne Control Cleanser",
        "type": "Acne cleanser · 水杨酸清洁",
        "ingredient_note": "常见美国版本含 2% Salicylic Acid；请核对当地包装。",
        "role": "痤疮/粉刺管理的清洁产品候选。",
        "caution": "可能引起干燥或刺激；与其他酸类或祛痘活性产品叠加时需谨慎。",
        "active": True,
        "url": "https://www.cerave.com/skincare/cleansers/acne-salicylic-acid-cleanser",
        "tags": ["comedonal", "oily"],
    },
    {
        "id": "cerave_bha_gel",
        "name": "CeraVe Acne Control Gel",
        "type": "Leave-on acne treatment · 水杨酸凝胶",
        "ingredient_note": "2% Salicylic Acid；配方还含 glycolic acid、lactic acid 等 AHA 成分（以当地标签为准）。",
        "role": "痤疮管理和肤质纹理改善的活性产品候选。",
        "caution": "含 BHA/AHA，可能增加干燥和刺激；不要仅因平台期自动与其他活性产品叠加。",
        "active": True,
        "url": "https://www.cerave.com/skincare/acne/acne-control-gel",
        "tags": ["comedonal", "texture"],
    },
    {
        "id": "cerave_bpo_cleanser",
        "name": "CeraVe Acne Foaming Cream Cleanser",
        "type": "Acne cleanser · 过氧化苯甲酰清洁",
        "ingredient_note": "常见美国版本含 4% Benzoyl Peroxide；请核对当地包装。",
        "role": "痤疮管理的清洁产品候选。",
        "caution": "可能引起干燥和刺激，也可能漂白织物；避免自行叠加其他刺激性活性产品。",
        "active": True,
        "url": "https://www.cerave.com/skincare/cleansers/acne-benzoyl-peroxide-cleanser",
        "tags": ["inflammatory"],
    },
    {
        "id": "lrp_adapalene",
        "name": "La Roche-Posay Effaclar Adapalene Gel 0.1%",
        "type": "Topical retinoid · 外用维 A 类",
        "ingredient_note": "Adapalene 0.1%（以当地包装标签为准）。",
        "role": "痤疮管理的活性产品候选，需特别关注耐受性和当地标签。",
        "caution": "可能出现干燥、脱屑和刺激；孕期/备孕/哺乳或特殊皮肤情况，使用前咨询医疗专业人员。",
        "active": True,
        "url": "https://www.laroche-posay.us/our-products/face/acne-products/effaclar-adapalene-gel-0.1%25-topical-retinoid-for-acne-3606000527553.html",
        "tags": ["comedonal", "mixed"],
    },
    {
        "id": "lrp_az_gel",
        "name": "La Roche-Posay Effaclar A.Z. Gel",
        "type": "Azelaic-acid-based treatment · 壬二酸类护理",
        "ingredient_note": "Azelaic-acid-based formula；具体浓度和成分以当地产品标签为准。",
        "role": "可作为痘印/肤色不均和痤疮管理的产品候选，需结合当地配方及专业建议。",
        "caution": "个体仍可能出现刺痛、干燥或刺激；不要仅凭 AI 结果开始多种活性成分。",
        "active": True,
        "url": "https://www.laroche-posay.us/our-products/face/acne-products/effaclar-a.z.-gel-azelaic-acid-acne-treatment-3337875920735.html",
        "tags": ["post_acne", "mixed"],
    },
]

CURRENT_USE_PRODUCTS = [p["name"] for p in PRODUCTS[:3]]


def product_by_id(product_id):
    return next((p for p in PRODUCTS if p.get("id") == product_id), None)


def product_by_name(name):
    normal = str(name).strip().lower()
    return next((p for p in PRODUCTS if p["name"].lower() == normal), None)


PRODUCTS.extend(
    [
        dict(
            name="CeraVe PM Facial Moisturizing Lotion",
            url="https://www.cerave.com/skincare/moisturizers/pm-facial-moisturizing-lotion",
        ),
        dict(
            name="CeraVe Hydrating Facial Cleanser",
            url="https://www.cerave.com/skincare/cleansers/hydrating-facial-cleanser",
        ),
    ]
)
CN = [
    "水杨酸祛痘洁面",
    "祛痘凝胶",
    "过氧化苯甲酰泡沫洁面",
    "理肤泉阿达帕林凝胶",
    "理肤泉壬二酸凝胶",
    "夜间保湿乳",
    "温和保湿洁面",
]
