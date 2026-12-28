# SkinMatch AI 3.0 — Model Card / 模型说明卡

## Overview / 概述

SkinMatch AI 3.0 is a bilingual demonstration prototype for post-recommendation skincare support. It is designed to illustrate how an existing skincare recommendation journey could be extended with tolerance monitoring, efficacy tracking, product matching and follow-up.

SkinMatch AI 3.0 是一个中英双语演示原型，用于展示如何在既有护肤产品推荐流程之后，增加耐受性监测、疗效追踪、产品匹配和持续随访服务。

## Intended use / 预期用途

- Demonstrate a user journey for a business competition or product concept review.
- Organize user-reported symptoms and product-use history.
- Demonstrate basic image-quality checks and experimental colour-feature extraction.
- Illustrate transparent rule-based tolerance and efficacy summaries.
- Preserve manually imported original-AI recommendations as an input to product matching.

- 用于商赛或产品概念评审中的用户流程演示。
- 整理用户自述症状与产品使用记录。
- 演示基础图像质量检查和实验性颜色特征提取。
- 展示透明规则下的耐受性与疗效摘要。
- 将手动导入的原有 AI 推荐作为产品匹配输入之一。

## Not intended for / 非预期用途

- Medical diagnosis, treatment, prescription or emergency triage.
- Determining whether a user has acne, rosacea, allergy, infection or skin-barrier damage.
- Determining drug resistance or proving that a product caused a reaction.
- Automatically increasing dosage, combining active ingredients or changing medication.
- Replacing dermatologists, clinicians, official brand systems or professional testing.

- 不用于医疗诊断、治疗、处方或急救分诊。
- 不用于判断用户是否患有痤疮、玫瑰痤疮、过敏、感染或皮肤屏障损伤。
- 不用于判断药物耐药性，也不能证明某款产品导致了某种反应。
- 不自动增加用量、叠加活性成分或改变药物方案。
- 不替代皮肤科医生、临床专业人员、品牌官方系统或专业检测。

## Components / 模块

1. Image quality and face-box localization / 图像质量与人脸框定位.
2. Experimental colour statistics for approximate facial zones / 面部近似区域的实验性颜色统计.
3A. Rule-based tolerance screening using self-reported redness, dryness, stinging, peeling and timing / 基于用户反馈的规则性耐受筛查.
3B. User-entered efficacy trend and plateau screen / 基于用户录入数据的疗效趋势与平台期筛查.
4. Product matching against a five-product priority catalogue / 五款优先产品目录匹配.
5. Session-based follow-up history and optional professional-testing information / 会话内随访历史与可选专业检测信息.

## Data and privacy / 数据与隐私

Uploaded images are processed by the server hosting the app. This prototype does not intentionally persist uploaded photos in the follow-up history. Follow-up records are stored in the current Streamlit session only and may be lost when the session ends or the app restarts.

上传照片会由托管应用的服务器处理。本原型不会主动将照片写入随访历史。随访记录仅保存在当前 Streamlit 会话中，会话结束或应用重启后可能丢失。

A production service requires explicit consent, authentication, encrypted storage, per-user access control, data retention and deletion workflows, and a privacy/security review.

正式服务需要明确授权、身份验证、加密存储、用户级访问控制、数据保留与删除流程，以及隐私和安全审查。

## Known limitations / 已知局限

- Face-box localization is not precise facial landmarking.
- Colour statistics are highly sensitive to lighting, camera settings, skin tone, makeup and image compression.
- The redness score is not clinically validated.
- User-entered lesion counts are not image-model detections.
- Rule-based scores are illustrative and have not been clinically validated.
- Product ingredient information can vary by country and product version.

- 人脸框定位不等于精确面部关键点识别。
- 颜色统计容易受到光线、相机参数、肤色、妆容和图片压缩影响。
- 泛红指标未经临床验证。
- 用户录入的皮损数量不是图像模型识别结果。
- 规则评分仅供演示，未经临床验证。
- 产品成分信息可能因国家、地区和产品版本而不同。

## Human oversight / 人工监督

Any real-world recommendation must be reviewed against current local product labels, user context and qualified professional advice. Severe or rapidly worsening symptoms require appropriate medical assessment rather than automated product recommendations.

任何真实场景中的建议都必须结合当地最新产品标签、用户实际情况和合格专业人员意见进行审核。严重或快速恶化的症状应接受适当医疗评估，而不是依赖自动产品推荐。
