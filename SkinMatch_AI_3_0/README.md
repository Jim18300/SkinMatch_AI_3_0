# SkinMatch AI 3.0 — 中英双语 Streamlit 原型 / Bilingual Streamlit Prototype

**Personalized Skincare Intelligence · 个性化护肤智能管理**

SkinMatch AI extends an existing skincare recommendation journey with post-recommendation services:
- Tolerance monitoring / 耐受性监测
- Efficacy tracking / 疗效追踪
- Product matching and safety screening / 产品匹配与安全筛选
- Continuous monitoring, sample-interest and professional-testing placeholders / 持续监测、样品意向与专业检测入口

> Demo notice / 演示说明: This is an innovation prototype, not an official L’Oréal system, medical device or diagnostic tool. It does not diagnose skin disease, prescribe medication, determine drug resistance or replace professional advice. 本项目不是欧莱雅官方系统、医疗器械或诊断工具，不用于诊断皮肤疾病、开具处方或判断药物耐药性。

## 1. Product flow / 产品流程

1. **User Input / 用户输入** — single selfie, three-angle selfies, or paid professional-analysis information. Questionnaire and original-AI result import are optional. / 单张自拍、三角度自拍或付费专业检测入口；问卷与原有 AI 结果导入均为可选。
2. **Image Processing / 图像处理** — image quality, face-box localization and experimental colour features. / 图像质量、人脸框定位与实验性颜色特征。
3A. **Tolerance Monitoring / 耐受性监测** — redness, dryness, stinging, peeling, timing and product exposure. / 泛红、干燥、刺痛、脱皮、症状时间关系与产品暴露。
3B. **Efficacy Tracking / 疗效追踪** — user-confirmed lesion-count change, improvement rate/speed and possible plateau. / 用户确认的皮损数量变化、改善率、改善速度与平台期提示。
   - **3A and 3B are parallel modules / 3A 与 3B 是并列模块。**
4. **Product Matching / 产品匹配** — preserves imported original-AI recommendations and adds tolerance/efficacy screening. The five priority products are maintained in `skinmatch/catalog.py`. / 保留导入的原有 AI 推荐，并叠加耐受性与疗效筛选；五款优先产品维护在 `skinmatch/catalog.py`。
5. **Continuous Monitoring / 持续监测** — follow-up records, trends, sample interest and optional professional-testing information. / 随访记录、趋势、样品意向与可选专业检测信息。

## 2. Run locally on macOS / macOS 本地运行

Use Python 3.10 or 3.11. Python 3.11 is recommended for this prototype.

```bash
# 1. Open Terminal in this project folder
# 2. Create and activate a virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Start the app
python -m streamlit run app.py
```

Open the local URL printed in Terminal, usually `http://localhost:8501`.

Windows PowerShell activation:
```powershell
.venv\Scripts\Activate.ps1
```

## 3. Deploy for public access / 部署为公开网址

1. Create a GitHub repository. Use a private repository if you want to protect source code.
2. Upload the contents of this project folder (not the ZIP itself).
3. Sign in to Streamlit Community Cloud and create an app from the repository.
4. Set the main file path to `app.py`.
5. Deploy, then configure app sharing/public access as appropriate.

- Streamlit Community Cloud: https://share.streamlit.io/
- GitHub: https://github.com/

Do not upload user photos, personal data, API keys, secrets or `.venv` to GitHub.

## 4. Project structure / 项目结构

```text
SkinMatch_AI_3_0/
├── app.py
├── requirements.txt
├── README.md
├── MODEL_CARD.md
├── sample_original_ai_result.json
├── skinmatch/
│   ├── analysis.py
│   ├── catalog.py
│   └── history.py
├── data/
│   ├── partner_locations.csv
│   └── testing_services.csv
└── tests/
    └── test_core.py
```

## 5. Original AI integration / 原有 AI 集成

The prototype supports manual entry and JSON import for original-AI concerns and product recommendations. It does **not** connect to L’Oréal's official systems. A real integration requires an authorized API, partner data export or approved interface.

当前原型支持手动输入或 JSON 导入原有 AI 的皮肤问题与产品推荐，但没有连接欧莱雅官方系统。真实集成需要获得授权的 API、合作方数据导出或批准的数据接口。

## 6. Professional testing / 专业检测

The paid professional route currently explains the concept and links to public information about Lancôme Cell BioPrint:
https://www.loreal.com/en/articles/science-and-technology/cell-bioprint/

The app is **not** connected to Cell BioPrint devices, store appointment systems, payment systems or official pricing feeds. Do not invent store addresses, service availability or prices. Populate the CSV files only with verified partner information:
- `data/partner_locations.csv`
- `data/testing_services.csv`

当前专业版是服务说明与意向入口，尚未连接 Cell BioPrint 仪器、门店预约、支付或官方价格数据。门店、项目和价格只能使用经过核实的信息。

## 7. Limitations and production requirements / 局限与正式上线要求

- Image processing performs basic image-quality checks, face-box detection and experimental colour statistics. It does not diagnose acne, identify lesion types, detect skin-barrier damage or produce a clinically validated redness score.
- Lesion counts are entered and confirmed by the user; they are not automatically counted by the image model.
- Tolerance scores and plateau detection are transparent demo rules, not validated clinical scales.
- Follow-up history is stored in the current Streamlit session only. It is not a persistent, secure multi-user database.
- Uploaded photos are transmitted to the server hosting the app for processing. Before inviting real users, implement authentication, informed consent, secure storage, access controls, retention/deletion controls and a privacy review.
- Product formulas vary by market and may change. Verify the current local package and official product information.

- 图像处理仅包含基础图像质量检查、人脸框定位和实验性颜色统计，不诊断痤疮、不识别具体皮损类型、不检测皮肤屏障损伤，也不产生经过临床验证的泛红评分。
- 皮损数量由用户确认录入，不是图像模型自动计数。
- 耐受性评分与平台期识别是透明的演示规则，不是经过验证的临床量表。
- 随访历史仅保存在当前 Streamlit 会话中，不是持久化、安全的多用户数据库。
- 自拍照片会传输至托管应用的服务器进行处理。正式开放前，必须完善身份验证、知情同意、安全存储、访问控制、数据保留/删除和隐私审查。
- 产品配方因市场而异且可能变化，请核对当地最新包装及官方产品信息。

## 8. Suggested production roadmap / 正式产品升级路线

1. Authorized integration with the original AI / 授权接入原有 AI。
2. Validated product and market-specific ingredient data / 经核实的产品与市场配方数据库。
3. Evaluated models and clinically reviewed decision rules / 经过评估的模型与专业审核的决策规则。
4. User accounts and per-user database / 用户账号与独立用户数据库。
5. Verified store/service feeds and secure booking / 官方门店服务数据与安全预约。
6. Privacy, security, accessibility and clinical-safety review / 隐私、安全、无障碍与临床安全审查。
