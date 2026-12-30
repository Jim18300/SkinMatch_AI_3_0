from datetime import date


def compare(first, last, history):
    a, b = first["analysis"], last["analysis"]
    days = (
        date.fromisoformat(last["photo_date"]) - date.fromisoformat(first["photo_date"])
    ).days
    status = "ok"
    if days <= 0:
        status = "single"
    elif first["file_hash"] == last["file_hash"]:
        status = "repeat"
    elif (
        abs(a["light"] - b["light"]) > 24
        or abs(a["tone"] - b["tone"]) > 9
        or max(a["scale"], b["scale"]) > 2 * min(a["scale"], b["scale"])
    ):
        status = "light"
    if status != "ok":
        return status, None, None, None, False
    delta = round(b["red"] - a["red"], 1)
    level = sum(delta >= t for t in (5, 15, 25))
    improvement = 100 * (a["spots"] - b["spots"]) / a["spots"] if a["spots"] else None
    unique = {
        r["file_hash"]
        for r in history
        if first["photo_date"] <= r["photo_date"] <= last["photo_date"]
        and abs(r["analysis"]["light"] - a["light"]) <= 24
        and abs(r["analysis"]["tone"] - a["tone"]) <= 9
        and max(r["analysis"]["scale"], a["scale"])
        <= 2 * min(r["analysis"]["scale"], a["scale"])
    }
    slow = days >= 56 and len(unique) >= 3 and a["spots"] >= 5 and improvement < 20
    return status, delta, level, improvement, slow
