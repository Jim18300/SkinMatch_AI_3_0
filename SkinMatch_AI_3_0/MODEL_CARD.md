# Model Card — SkinMatch AI 4.1

## System purpose
A bilingual innovation prototype demonstrating photo-based acne appearance tracking, tolerance screening and conservative product matching.

## Intended use
- Demonstrate a product workflow for an acne-focused skincare prototype.
- Compare the same user's ordinary photos over time under similar conditions.
- Explain how tolerance signals can take priority over efficacy-driven product changes.
- Demonstrate a fixed five-product recommendation whitelist.

## Not intended for
- Diagnosis or classification of acne or other skin disease.
- Confirming papules, pustules, comedones, infection, rosacea, dermatitis or barrier damage.
- Proving medication efficacy, drug resistance or treatment failure.
- Prescribing, changing dose, or automatically combining active ingredients.
- Emergency triage or replacement of professional medical advice.

## Inputs
- One front-facing photo at baseline and optional follow-up photos.
- Current product selection from three defined products.
- Optional free-text current product/ingredient input.
- One initial stinging response.
- Optional approximate duration of current product use.

## Outputs
- Photo-quality indicators.
- Heuristic visible acne-like spot candidate count, red candidate count and dark candidate count.
- Heuristic visible redness index and pattern (for tolerance screening only).
- Tolerance risk category.
- Trend label: baseline, improving, stable, worsening, possible plateau, or insufficient data.
- At most one alternative from the five-product catalogue, subject to conservative safety gates.

## Methods
- OpenCV Haar cascade for approximate frontal-face detection.
- OpenCV/NumPy colour, local-contrast and connected-component heuristics for visible spot candidates.
- Lab/YCrCb colour heuristics for a relative redness index.
- Rule-based tolerance and product matching.
- No neural network, trained lesion detector or clinical dataset is included.

## Key assumptions
- Follow-up photos are taken by the same user under broadly comparable lighting, distance, angle and camera conditions.
- The user accurately reports current products and stinging.
- Ingredient text supplied for `Other` is accurate enough to detect common active ingredients; unknown inputs are treated conservatively.

## Limitations and risks
- Candidate counts may include freckles, pores, shadows, hair, makeup, skin texture and image noise.
- The algorithm may miss subtle lesions and may perform differently across skin tones, lighting and devices.
- A selfie cannot establish treatment adherence, duration of use, diagnosis or cause of redness.
- The eight-week adequacy threshold is a prototype rule, not a universal medical standard.
- A no-response trend does not imply pharmacological tolerance or resistance.
- Product formulations and regulatory status vary by market.

## Human oversight
The system does not prescribe or adjust dosage. Any proposed alternative is a discussion candidate only. Persistent/worsening acne, painful lesions, scarring, significant irritation or severe symptoms require professional assessment.

## Privacy
The demo does not include authentication or secure long-term per-user storage. Real-user deployment requires consent, data minimization, secure storage, retention/deletion policies and access controls.
