import csv
from io import StringIO


def get_followups(session_state):
    return list(session_state.get("followups", []))


def add_followup(session_state, record):
    rows = list(session_state.get("followups", []))
    rows.append(record)
    rows.sort(key=lambda row: row.get("date", ""))
    session_state["followups"] = rows


def export_followups(rows):
    output = StringIO()
    if not rows:
        return ""
    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")
