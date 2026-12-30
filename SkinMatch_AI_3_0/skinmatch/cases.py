import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "case_studies.json"


def load_cases(path=None):
    target = Path(path or DATA_FILE)
    if not target.exists():
        return []
    with target.open("r", encoding="utf-8") as f:
        return json.load(f)


def find_similar_cases(cases, profile, tolerance_level="LOW", plateau_label="数据不足"):
    profile = profile or {}
    skin_type = profile.get("skin_type", "不确定")
    acne_pattern = profile.get("acne_pattern", "混合型")
    scored = []
    for case in cases:
        score = 0
        if skin_type != "不确定" and case.get("skin_type") == skin_type:
            score += 2
        if acne_pattern and case.get("acne_pattern") == acne_pattern:
            score += 2
        if case.get("tolerance_context") == tolerance_level:
            score += 1
        if ("平台期" in plateau_label) == bool(case.get("plateau_context")):
            score += 1
        scored.append((score, case))
    return [case for _, case in sorted(scored, key=lambda item: item[0], reverse=True)]
