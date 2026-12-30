from skinmatch.analysis import calculate_acne_efficacy, calculate_tolerance, detect_plateau, summarize_images
from skinmatch.catalog import INPUT_PRODUCTS, PRODUCTS, analyse_other_product, match_products


def test_acne_efficacy_uses_spot_candidates_not_redness():
    baseline = {"acne_candidate_count": 12, "inflammatory_candidate_count": 7, "comedone_like_candidate_count": 5}
    current = {"acne_candidate_count": 6, "inflammatory_candidate_count": 3, "comedone_like_candidate_count": 3}
    records = [
        {"date": "2026-01-01", "acne_candidate_count": 12, "redness_index": 70},
        {"date": "2026-02-01", "acne_candidate_count": 6, "redness_index": 95},
    ]
    result = calculate_acne_efficacy(baseline, current, records, treatment_duration_weeks=8)
    assert result["status"] == "IMPROVING"
    assert result["improvement_pct"] == 50.0
    assert "痘痘候选点" in result["change_label"]


def test_missing_acne_data_is_not_a_fake_zero():
    result = calculate_acne_efficacy(None, None, [])
    assert result["status"] == "INSUFFICIENT"
    assert result["delta"] is None


def test_first_photo_only_establishes_baseline():
    baseline = {"acne_candidate_count": 9}
    result = calculate_acne_efficacy(baseline, baseline, [{"date": "2026-01-01", "acne_candidate_count": 9}])
    assert result["status"] == "BASELINE"
    assert result["improvement_pct"] is None


def test_acne_plateau_uses_three_candidate_count_records():
    rows = [
        {"date": "2026-01-01", "acne_candidate_count": 14},
        {"date": "2026-01-08", "acne_candidate_count": 14},
        {"date": "2026-01-15", "acne_candidate_count": 13},
    ]
    assert detect_plateau(rows) is True


def test_tolerance_uses_redness_and_stinging():
    data = {"stinging": True, "active_product_count": 1}
    image = {"face_detected": True, "redness_index": 66, "redness_code": "R2", "confidence": "MEDIUM"}
    result = calculate_tolerance(data, [image])
    assert result["level"] == "HIGH"
    assert result["redness_index"] == 66


def test_tolerance_missing_image_does_not_return_low_risk():
    result = calculate_tolerance({"stinging": False, "active_product_count": 0}, [])
    assert result["level"] == "INSUFFICIENT"
    assert result["redness_index"] is None


def test_other_product_active_detection():
    result = analyse_other_product("Brand X 2% salicylic acid serum")
    assert "salicylic" in result["active_classes"]
    assert result["unknown_active"] is False


def test_unknown_other_product_blocks_automatic_new_active():
    result = match_products(
        current_product_ids=[],
        other_product_text="Brand X acne gel",
        tolerance={"level": "LOW", "stinging": False},
        efficacy={"status": "BASELINE", "adequate_trial": False},
        acne_metrics={"acne_pattern": "INFLAMMATORY_DOMINANT"},
        other_profile=analyse_other_product("Brand X acne gel"),
    )
    assert result["recommendation_id"] is None
    assert result["recommendation_type"] == "VERIFY"


def test_switch_candidate_after_adequate_no_response_is_from_five_products():
    result = match_products(
        current_product_ids=["cerave_acne_control_cleanser"],
        other_product_text="",
        tolerance={"level": "LOW", "stinging": False},
        efficacy={"status": "NO_RESPONSE", "adequate_trial": True},
        acne_metrics={"acne_pattern": "INFLAMMATORY_DOMINANT"},
        other_profile=analyse_other_product(""),
    )
    assert result["recommendation_type"] == "SWITCH_REVIEW"
    assert result["recommendation_id"] == "cerave_bpo_cleanser"
    assert result["recommendation_id"] in {p["id"] for p in PRODUCTS}


def test_high_tolerance_does_not_add_another_active():
    result = match_products(
        current_product_ids=["cerave_acne_control_cleanser"],
        other_product_text="",
        tolerance={"level": "HIGH", "stinging": True},
        efficacy={"status": "NO_RESPONSE", "adequate_trial": True},
        acne_metrics={"acne_pattern": "COMEDONE_LIKE_DOMINANT"},
        other_profile=analyse_other_product(""),
    )
    assert result["recommendation_id"] is None
    assert result["recommendation_type"] == "HOLD"


def test_input_three_and_recommendation_five_are_separate():
    assert len(INPUT_PRODUCTS) == 3
    assert len(PRODUCTS) == 5
    assert {p["id"] for p in INPUT_PRODUCTS}.issubset({p["id"] for p in PRODUCTS})


def test_cleanser_can_lead_to_one_leave_on_add_on_candidate_for_review():
    result = match_products(
        current_product_ids=["cerave_acne_control_cleanser"],
        other_product_text="",
        tolerance={"level": "LOW", "stinging": False},
        efficacy={"status": "NO_RESPONSE", "adequate_trial": True},
        acne_metrics={"acne_pattern": "COMEDONE_LIKE_DOMINANT"},
        other_profile=analyse_other_product(""),
    )
    assert result["recommendation_type"] == "ADD_ON_REVIEW"
    assert result["recommendation_id"] == "lrp_adapalene"
