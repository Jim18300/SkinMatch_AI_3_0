# SkinMatch AI 5.0 — Skin Sensor Pro Edition

**From photo-based acne tracking to a personal, multi-dimensional skin timeline.**  
从照片追踪痤疮，到结合 Skin Sensor Pro 概念设备的长期皮肤档案。

> Independent student innovation prototype. Not an official L’Oréal product, medical device, diagnostic service, prescription system, or connection to L’Oréal internal databases.

## 1. What's included

- Nickname-only profile; no email, phone, social login or third-party account.
- Batch multi-day photo archive. Dates and angles are inferred from filenames and editable before saving.
- SQLite profile, photo, sensor scan, feedback and assessment storage.
- Skin Sensor Pro interface in every workflow step.
- Spherical multi-sensor concept, simulated sensor readings, five facial zones and a stylized interactive 3D face surface.
- 3A Tolerance Monitoring and 3B Acne Efficacy Tracking.
- Adaptive Product Matching using the original fixed five-product catalogue.
- Similar Skin Journeys synthetic case library.
- Simple 7-day trend extrapolation after at least three sensor scans.
- JSON data export and profile deletion.

## 2. Workflow

1. **Profile & Photo Archive** — create a nickname, set skin type/acne pattern/current product use, upload multiple dates of photos, edit dates/angles and archive.
2. **Skin Sensor Pro Scan** — choose a date, run a simulated spherical-device scan, review hydration, surface pH, texture, sebum, temperature, redness and a 3D surface concept.
3A. **Tolerance Monitoring** — combine self-reported redness, dryness, stinging, peeling and itching with supplementary sensor flags.
3B. **Acne Efficacy Tracking** — save user-confirmed lesion counts, compare the time series and flag a possible plateau only when enough records exist.
4. **Adaptive Product Matching** — combine tolerance, efficacy, current products and skin profile to show one candidate or hold a recommendation.
5. **Longitudinal Dashboard** — compare dates, view photos and sensor scans, review trend estimates, export or delete data.
6. **Similar Skin Journeys** — compare the user's profile with synthetic case examples.

Every step contains a contextual Skin Sensor Pro panel. The full device interface is in Step 2.

## 3. Original five-product catalogue

1. CeraVe Acne Control Cleanser — commonly listed with 2% salicylic acid.
2. CeraVe Acne Control Gel — 2% salicylic acid plus AHA ingredients in US product information.
3. CeraVe Acne Foaming Cream Cleanser — commonly listed with 4% benzoyl peroxide.
4. La Roche-Posay Effaclar Adapalene Gel 0.1%.
5. La Roche-Posay Effaclar A.Z. Gel — azelaic-acid-based product; verify the local ingredient list.

The original three current-use input choices remain the first three CeraVe acne products. `Other product` is screening-only: if ingredients cannot be verified, the system conservatively holds new active recommendations.

Formulas, concentrations, availability and regulatory status vary by country and may change. Check current local packaging and official product information.

## 4. Skin Sensor Pro — concept, not real hardware

The spherical core is a design concept for a future home-use professional-style sensor. The interface illustrates possible channels: hydration-related signal, skin-surface pH, surface texture/unevenness, sebum-related signal, surface temperature, redness distribution and acne morphology candidate mapping.

**No physical sensor is connected. All readings are simulated demo values.** The 3D face is a stylized visualization, not a true reconstruction from the uploaded photograph. The prototype does not measure deeper skin layers, diagnose barrier damage, or prove product intolerance.

A real product would require validated sensing hardware, calibration, repeatability studies, skin-tone/age validation, clinical review, safety testing and regulatory assessment.

## 5. Decision logic

- Tolerance first: high or urgent signals block new active-product recommendations.
- Moderate irritation signals hold new active products while the user reviews symptoms and product exposure.
- Improving or insufficient data: maintain the current recorded plan and continue observation.
- Possible plateau: inspect adherence, duration and product use before discussing one alternative.
- Worsening: prioritize safety and professional review.
- No automatic dose increase, no automatic layering of active ingredients, and no drug-resistance diagnosis.

The 8-week review threshold is a prototype rule, not a universal clinical standard. A plateau does not equal drug resistance.

## 6. Run locally

Recommended Python: 3.10 or 3.11.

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

## 7. Deploy to Streamlit Community Cloud

The inner folder is named `SkinMatch_AI_3_0` to help preserve the current app path.

1. Unzip `SkinMatch_AI_5_0.zip`.
2. Open `SkinMatch_AI_5_0/SkinMatch_AI_3_0/`.
3. Replace the contents of the existing GitHub app folder with the contents of this inner folder.
4. Keep the Streamlit main file path as `SkinMatch_AI_3_0/app.py` if that is the current configured path.
5. Commit and push. Streamlit should rebuild automatically; if not, use Manage app → Reboot.
6. Do not commit `data/skinmatch_v5.db`, uploaded photos, personal data or secrets.

## 8. Privacy and persistence limitations

This version uses local SQLite and local server-side photo storage. It is suitable for a controlled prototype/demo, not production use with real sensitive skin images.

- Nickname-only profiles are **not secure authentication**. The profile token is carried in the URL. Anyone with a user's full profile URL may be able to access that profile. Do not share the full URL.
- The app does not use external login or a third-party database.
- Streamlit Community Cloud's local filesystem is not guaranteed permanent storage. Data may be lost when the app is rebuilt, restarted, moved or its instance changes. Persistent multi-user production storage requires a secure persistent database and proper authentication.
- Before collecting real user photos, add explicit consent, encryption, access controls, retention/deletion policy, privacy review and secure authentication.
- This demo is not a medical device, does not diagnose acne or skin disease, and does not prescribe medication.
