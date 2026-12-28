from skinmatch.analysis import calculate_efficacy, calculate_tolerance, detect_plateau


def test_tolerance_low():
    data = {
        "redness": 0, "dryness": 0, "stinging": 0, "peeling": 0,
        "redness_location": "不确定",
        "onset": "不确定/没有明显关系",
        "symptom_trend": "不确定",
        "current_products": [],
    }
    assert calculate_tolerance(data)["level"] == "LOW"


def test_tolerance_urgent():
    data = {
        "redness": 0, "dryness": 0, "stinging": 0, "peeling": 0,
        "redness_location": "不确定",
        "onset": "不确定/没有明显关系",
        "symptom_trend": "不确定",
        "current_products": [],
        "breathing_issue": True,
    }
    assert calculate_tolerance(data)["urgent"] is True


def test_efficacy():
    result = calculate_efficacy(20, 10, 5, [])
    assert result["improvement"] == 50.0
    assert result["speed_label"] == "2.00 个/周"


def test_plateau():
    records = [
        {"date": "2026-12-01", "lesion_count": 12},
        {"date": "2026-12-08", "lesion_count": 12},
        {"date": "2026-12-15", "lesion_count": 11},
    ]
    assert detect_plateau(records) is True


def test_worsening_is_not_plateau():
    records = [
        {"date": "2026-12-01", "lesion_count": 10},
        {"date": "2026-12-08", "lesion_count": 12},
        {"date": "2026-12-15", "lesion_count": 14},
    ]
    assert detect_plateau(records) is False
