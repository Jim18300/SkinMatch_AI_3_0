from skinmatch.database import (
    init_db, create_user, get_user, update_user_profile,
    save_scan, get_scans, save_feedback, get_feedback, save_photo, get_photos,
)
from skinmatch.logic import evaluate_tolerance, calculate_efficacy, recommend_product
from skinmatch.sensor import simulate_sensor_readings
from skinmatch.cases import load_cases, find_similar_cases


def test_tolerance_high_and_urgent():
    high = evaluate_tolerance({"redness": 3, "dryness": 3, "stinging": 3, "peeling": 2})
    assert high["level"] == "HIGH"
    urgent = evaluate_tolerance({"breathing_issue": True})
    assert urgent["level"] == "URGENT REVIEW"


def test_efficacy_plateau_is_not_resistance():
    rows = [
        {"date": "2026-01-01", "lesion_count": 20},
        {"date": "2026-01-15", "lesion_count": 20},
        {"date": "2026-01-29", "lesion_count": 19},
    ]
    result = calculate_efficacy(rows)
    assert result["plateau"] is True
    assert "不代表药物耐药" in " ".join(result["reasons"])


def test_high_tolerance_blocks_active_recommendation():
    result = recommend_product(
        {"current_products": [], "acne_pattern": "黑头/闭口为主"},
        {"level": "HIGH"}, {},
    )
    assert result["status"] == "HOLD"
    assert result["primary"] is None


def test_no_active_stacking_when_current_product_exists():
    profile = {
        "current_products": ["CeraVe Acne Control Cleanser"],
        "acne_pattern": "混合型",
        "use_frequency": "基本按计划使用",
    }
    result = recommend_product(profile, {"level": "LOW"}, {"weeks": 3, "plateau": False})
    assert result["status"] == "MAINTAIN"
    assert result["primary"] == "cerave_bha_cleanser"
    assert result["alternative"] is None


def test_sensor_simulation_is_deterministic():
    a = simulate_sensor_readings("abc", "2026-12-30", 2)
    b = simulate_sensor_readings("abc", "2026-12-30", 2)
    assert a == b
    assert a["mode"] == "SIMULATED DEMO DATA"


def test_database_round_trip(tmp_path):
    db = tmp_path / "test.db"
    uploads = tmp_path / "uploads"
    init_db(db)
    uid = create_user("Tester", db)
    assert get_user(uid, db)["nickname"] == "Tester"
    update_user_profile(uid, {"skin_type": "油性"}, db)
    assert get_user(uid, db)["profile"]["skin_type"] == "油性"
    save_scan(uid, "2026-12-30", simulate_sensor_readings(uid, "2026-12-30"), db)
    assert len(get_scans(uid, db)) == 1
    save_feedback(uid, "2026-12-30", {"redness": 1, "lesion_count": 10}, db)
    save_feedback(uid, "2026-12-30", {"dryness": 2}, db)
    feedback = get_feedback(uid, db)
    assert feedback[0]["redness"] == 1 and feedback[0]["dryness"] == 2
    result = save_photo(uid, b"fake-image-bytes", "2026-12-30_front.jpg", "2026-12-30", "front", {}, db, uploads)
    assert result["duplicate"] is False
    assert len(get_photos(uid, db)) == 1


def test_case_library_has_synthetic_examples():
    cases = load_cases()
    matches = find_similar_cases(cases, {"skin_type": "油性", "acne_pattern": "黑头/闭口为主"})
    assert len(matches) >= 1
    assert all("case_id" in c for c in matches)
