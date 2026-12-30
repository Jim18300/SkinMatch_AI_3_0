# Changelog

## 4.1 — 2026-12-30
- Corrected Step 3B from redness tracking to acne spot-candidate tracking.
- Added heuristic counts for visible spot candidates, red/inflammatory-looking candidates and dark/comedone-like candidates.
- Restricted Step 1 current-product selection to the original three CeraVe acne products, with an `Other` free-text option.
- Restored the fixed five-product recommendation catalogue: three CeraVe products plus Effaclar Adapalene Gel and Effaclar A.Z. Gel.
- Added ingredient parsing for common actives in user-entered products; unknown ingredients block automatic active escalation.
- Added tolerance-first matching and one-alternative-only logic after a sufficiently long observation period.
- Removed all non-catalogue sample recommendations; product cards only link to the five designated products.
- Reworked UI into a black/white/red, premium beauty-inspired layout with product packshots and `SHOP NOW` links.
- Changed follow-up tracking to use new photos plus the original product/stinging context without repeated questionnaires.
- Added unit tests for efficacy separation, ingredient detection and matching safety gates.

## 4.0 — 2026-12-29
- Simplified onboarding and added photo-based tolerance screening.
- Added visible redness index and R0/R1/R2/R3 heuristic labels.
- Added follow-up photo tracking.
