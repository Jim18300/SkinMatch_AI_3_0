# SkinMatch AI 4.1 — Bilingual Acne Efficacy & Tolerance Prototype

**From photo-based acne tracking to adaptive product matching.**  
从照片追踪痤疮变化，到结合耐受性进行动态产品匹配。

> This is an independent innovation prototype inspired by premium beauty digital experiences. It is not an official L'Oréal product, medical device, diagnostic service or prescription system.

## 1. What's new in 4.1 / 本次升级

- **Corrected Step 3B:** efficacy now tracks visible acne-spot candidates (total, red/inflammatory-looking and dark/comedone-like candidates), not redness. 泛红只用于 3A 耐受性；3B 专门追踪痤疮外观变化。
- **One-photo onboarding:** one front-facing selfie, the original three current-use acne products, an `Other` free-text field, and one stinging question. 用户只需上传一张正面照、选择当前产品并回答刺痛问题。
- **Separated product roles:** three original products are input choices; all five recommendation products are kept in one fixed catalogue. `Other` is used for ingredient screening only and is never recommended.
- **Adaptive matching:** when a sufficiently long observation period shows little improvement or worsening, the demo may show one alternative from the five-product catalogue. It does not automatically increase dosage or layer multiple acne actives.
- **Tolerance first:** visible redness, reported stinging, known active ingredients and unknown product ingredients can block automatic addition of another active.
- **Photo-only follow-up:** users upload a new photo; the app reuses the original product and stinging context instead of asking users to complete a repeated subjective questionnaire.
- **L'Oréal-inspired visual language:** white/black editorial layout, red accent, clean sans-serif typography, product packshots, and direct `SHOP NOW` links. No official logo is used.

## 2. Workflow / 流程

1. **User Input / 用户输入** — one selfie; select one or more of the original three current acne products; optionally enter another product; report stinging.
2. **Image Analysis / 图像分析** — estimate visible acne-like spot candidates and facial distribution; separately estimate a visible redness index.
3A. **Tolerance Monitoring / 耐受性** — redness pattern + stinging + current active-product exposure.
3B. **Acne Efficacy / 痤疮疗效** — compare visible spot-candidate counts over time; identify possible improvement, worsening or plateau.
4. **Product Matching / 产品匹配** — combine 3A and 3B; recommend only from the fixed five-product catalogue.
5. **Continuous Monitoring / 持续监测** — upload another photo; update acne and tolerance trends without a repeated questionnaire.

## 3. Product roles / 产品分工

### Step 1: current-use input choices (3 products)

1. CeraVe Acne Control Cleanser — 2% salicylic acid.
2. CeraVe Acne Control Gel — 2% salicylic acid; also contains glycolic and lactic acids.
3. CeraVe Acne Foaming Cream Cleanser — 4% benzoyl peroxide.

Users may also select `Other` and enter a product name/known active ingredients. The app detects common ingredient terms such as salicylic acid, benzoyl peroxide, adapalene, azelaic acid and AHAs. Unknown ingredients trigger a conservative hold rather than an automatic new active recommendation.

### Step 4: fixed recommendation catalogue (5 products)

1. CeraVe Acne Control Cleanser — [official product page](https://www.cerave.com/skincare/cleansers/acne-salicylic-acid-cleanser)
2. CeraVe Acne Control Gel — [official product page](https://www.cerave.com/skincare/acne/acne-control-gel)
3. CeraVe Acne Foaming Cream Cleanser — [official product page](https://www.cerave.com/skincare/cleansers/acne-benzoyl-peroxide-cleanser)
4. La Roche-Posay Effaclar Adapalene Gel 0.1% — [official product page](https://www.laroche-posay.us/our-products/face/acne-products/effaclar-adapalene-gel-0.1%25-topical-retinoid-for-acne-3606000527553.html)
5. La Roche-Posay Effaclar A.Z. Gel — [official product page](https://www.laroche-posay.us/our-products/face/acne-products/effaclar-a.z.-gel-azelaic-acid-acne-treatment-3337875920735.html)

Product formulas, availability and regulatory status vary by country. Verify local packaging and official local labeling. Product images are hotlinked from brand or retail product-image sources for this prototype; product buttons link to official product pages.

## 4. Decision logic / 决策逻辑

- **Improving:** maintain the current recorded product; do not add an active merely to accelerate results.
- **First photo / insufficient data:** establish a baseline; do not call it treatment failure.
- **Stable but under the demo observation threshold:** continue tracking; no automatic escalation.
- **Limited improvement / possible plateau after an adequate observation period:** if tolerance is low-risk and current actives are known, show one different-ingredient option from the five-product catalogue. A wash-off cleanser may lead to a possible leave-on add-on candidate; a leave-on active generally leads to a switch candidate. Both are for professional discussion, not automatic combination instructions.
- **Worsening:** if the observation period is short, prompt early professional review; if sufficient and tolerance allows, show one possible alternative for review.
- **High tolerance risk, stinging, multiple actives or unknown current ingredients:** hold new active recommendations.

The eight-week threshold is a prototype decision rule, not a universal clinical rule. It does not diagnose drug resistance. The system never advises users to increase dosage.

## 5. Technical implementation / 技术实现

- Python + Streamlit: bilingual UI, step navigation, state management and product matching.
- OpenCV + NumPy + Pillow: face detection, photo quality checks, heuristic redness index and visible spot-candidate detection.
- Pandas: photo-tracking history and chart.
- Rule engine: tolerance-first product matching, active-ingredient overlap checks and a fixed five-product recommendation whitelist.

### Important model limitation

The current prototype uses classical computer-vision heuristics, not a trained deep-learning model. Red and dark spot candidates can be confused with freckles, pores, shadows, hair, makeup, camera noise or normal skin texture. It cannot reliably distinguish papules, pustules, blackheads, whiteheads, cysts or other medical lesion types. The visible redness index is not a clinical score. No result should be presented as a diagnosis or proof of treatment efficacy.

A production-grade acne model would require consented, dermatologist-annotated, multi-skin-tone images; standardized photography; lesion-level labels; external validation; fairness analysis; and ongoing clinical/quality review.

## 6. Run locally / 本地运行

Recommended: Python 3.10 or 3.11.

```bash
cd SkinMatch_AI_3_0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed in Terminal, usually `http://localhost:8501`.

Run tests:

```bash
pytest -q
```

## 7. Deploy to Streamlit Community Cloud / 部署

1. Unzip the package.
2. Open the inner `SkinMatch_AI_3_0` folder.
3. Upload the **contents** of that folder to the existing GitHub repository path `SkinMatch_AI_3_0`, replacing the old files.
4. Keep the existing Main file path: `SkinMatch_AI_3_0/app.py`.
5. Commit the changes. Streamlit should rebuild automatically; if needed, use Manage app → Reboot.

Do not upload real user photos, personal data, API keys or secrets to GitHub.

## 8. Privacy and safety before real-user testing

Uploaded photos are processed by the Streamlit server. This demo keeps follow-up metrics in the active Streamlit session; it does not provide secure per-user long-term storage. Before testing with real users, implement explicit consent, authentication, secure storage, retention/deletion controls, access control, privacy review and a clear escalation route for severe symptoms.
