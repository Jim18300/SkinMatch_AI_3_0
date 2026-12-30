# Model Card — SkinMatch AI 5.0

## Intended use
A student innovation prototype demonstrating longitudinal acne-focused skincare tracking, tolerance-first product matching, a conceptual Skin Sensor Pro interface and synthetic case matching.

## Not intended for
- Medical diagnosis or treatment.
- Prescription, dose escalation or medication substitution.
- Confirming drug resistance or skin-barrier damage.
- Real sensor measurement.
- Clinical efficacy claims or product endorsement.

## Components
1. OpenCV/Pillow image quality and experimental color/spot-candidate heuristics.
2. Rule-based tolerance assessment from user-reported symptoms; simulated sensor flags are secondary context.
3. User-confirmed acne lesion-count time series and rule-based plateau detection.
4. Fixed five-product catalogue with conservative matching rules.
5. Deterministic simulated Skin Sensor Pro readings and a stylized Plotly 3D surface.
6. Synthetic case-study library and simple profile similarity scoring.
7. SQLite profile, photo, scan, feedback and assessment storage.

## Limitations
- Image heuristics are not trained or clinically validated and can confuse acne-like candidates with freckles, pores, shadows, hair, makeup and camera noise.
- Face-region boxes are approximate, not anatomical landmarks.
- Skin Sensor Pro values are simulated, not measured.
- The 3D face is not reconstructed from the uploaded photograph.
- Predictive trends are simple extrapolations, not validated machine learning.
- Case studies are fictional demo scenarios, not real L’Oréal internal data or customer outcomes.
- Nickname-only profiles are not secure authentication.
- Local SQLite/file storage is not a production multi-user storage system.

## Safety approach
- Tolerance signals take priority over efficacy.
- High/urgent risk blocks new active-product recommendations.
- Moderate risk holds new active ingredients.
- The system never automatically increases dosage or layers multiple active ingredients.
- A plateau is not labelled as drug resistance.
- Severe or persistent symptoms require professional assessment.

## Data handling
Photos and records are stored on the app server in a local SQLite database and uploads folder. The app includes JSON export and profile deletion. This is not encrypted production storage. Do not use real sensitive images in a public demo.
