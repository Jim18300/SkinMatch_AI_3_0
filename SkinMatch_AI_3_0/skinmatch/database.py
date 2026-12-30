import hashlib
import json
import re
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = Path(
    __import__("os").environ.get("SKINMATCH_DATA_DIR", ROOT / "data")
)
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "skinmatch_v5.db"
DEFAULT_UPLOAD_DIR = DEFAULT_DATA_DIR / "uploads"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def _db(db_path=None):
    path = Path(db_path or DEFAULT_DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path=None):
    with _db(db_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY, nickname TEXT NOT NULL,
            profile_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS photos (
            photo_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
            photo_date TEXT NOT NULL, filename TEXT NOT NULL, angle TEXT NOT NULL,
            stored_path TEXT NOT NULL, file_hash TEXT NOT NULL,
            analysis_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL,
            UNIQUE(user_id, photo_date, file_hash)
        );
        CREATE TABLE IF NOT EXISTS scans (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
            scan_date TEXT NOT NULL, sensor_json TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS feedback (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
            record_date TEXT NOT NULL, data_json TEXT NOT NULL, updated_at TEXT NOT NULL,
            UNIQUE(user_id, record_date)
        );
        CREATE TABLE IF NOT EXISTS assessments (
            assessment_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
            record_date TEXT NOT NULL, result_json TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_photos_user_date ON photos(user_id, photo_date);
        CREATE INDEX IF NOT EXISTS idx_scans_user_date ON scans(user_id, scan_date);
        CREATE INDEX IF NOT EXISTS idx_feedback_user_date ON feedback(user_id, record_date);
        """)


def create_user(nickname, db_path=None):
    user_id = uuid.uuid4().hex
    with _db(db_path) as conn:
        conn.execute(
            "INSERT INTO users(user_id,nickname,profile_json,created_at) VALUES(?,?,?,?)",
            (user_id, nickname[:24], "{}", _now()),
        )
    return user_id


def get_user(user_id, db_path=None):
    if not user_id:
        return None
    with _db(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
    if not row:
        return None
    result = dict(row)
    try:
        result["profile"] = json.loads(result.pop("profile_json") or "{}")
    except Exception:
        result["profile"] = {}
    return result


def update_user_profile(user_id, profile, db_path=None):
    with _db(db_path) as conn:
        conn.execute(
            "UPDATE users SET profile_json=? WHERE user_id=?",
            (json.dumps(profile, ensure_ascii=False), user_id),
        )


def _safe_name(filename):
    name = Path(filename).name
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name[:100] or "photo.jpg"


def save_photo(
    user_id,
    file_bytes,
    filename,
    photo_date,
    angle,
    analysis,
    db_path=None,
    upload_dir=None,
):
    digest = hashlib.sha256(file_bytes).hexdigest()
    root = Path(upload_dir or DEFAULT_UPLOAD_DIR)
    folder = root / user_id / str(photo_date)
    extension = Path(filename).suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        extension = ".jpg"
    target = folder / f"{digest[:16]}_{_safe_name(filename)}"

    # Check for duplicates before writing: otherwise a duplicate upload could
    # accidentally overwrite and then remove the file already referenced by DB.
    with _db(db_path) as conn:
        existing = conn.execute(
            "SELECT photo_id,stored_path FROM photos WHERE user_id=? AND photo_date=? AND file_hash=?",
            (user_id, str(photo_date), digest),
        ).fetchone()
        if existing:
            return {
                "photo_id": existing["photo_id"],
                "duplicate": True,
                "stored_path": existing["stored_path"],
            }

        folder.mkdir(parents=True, exist_ok=True)
        target.write_bytes(file_bytes)
        cur = conn.execute(
            """INSERT INTO photos
            (user_id,photo_date,filename,angle,stored_path,file_hash,analysis_json,created_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (
                user_id,
                str(photo_date),
                _safe_name(filename),
                angle,
                str(target),
                digest,
                json.dumps(analysis, ensure_ascii=False),
                _now(),
            ),
        )
        photo_id = cur.lastrowid
    return {"photo_id": photo_id, "duplicate": False, "stored_path": str(target)}


def _photo_row(row):
    item = dict(row)
    try:
        item["analysis"] = json.loads(item.pop("analysis_json") or "{}")
    except Exception:
        item["analysis"] = {}
    return item


def get_photos(user_id, db_path=None):
    with _db(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM photos WHERE user_id=? ORDER BY photo_date,photo_id",
            (user_id,),
        ).fetchall()
    return [_photo_row(r) for r in rows]


def get_photos_for_date(user_id, photo_date, db_path=None):
    with _db(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM photos WHERE user_id=? AND photo_date=? ORDER BY photo_id",
            (user_id, str(photo_date)),
        ).fetchall()
    return [_photo_row(r) for r in rows]


def save_scan(user_id, scan_date, sensor_data, db_path=None):
    with _db(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO scans(user_id,scan_date,sensor_json,created_at) VALUES(?,?,?,?)",
            (
                user_id,
                str(scan_date),
                json.dumps(sensor_data, ensure_ascii=False),
                _now(),
            ),
        )
        return cur.lastrowid


def _scan_row(row):
    item = dict(row)
    try:
        item.update(json.loads(item.pop("sensor_json") or "{}"))
    except Exception:
        item["readings"], item["zones"] = {}, []
    return item


def get_scans(user_id, db_path=None):
    with _db(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM scans WHERE user_id=? ORDER BY scan_date,scan_id", (user_id,)
        ).fetchall()
    return [_scan_row(r) for r in rows]


def get_scan_for_date(user_id, scan_date, db_path=None):
    with _db(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM scans WHERE user_id=? AND scan_date=? ORDER BY scan_id DESC LIMIT 1",
            (user_id, str(scan_date)),
        ).fetchone()
    return _scan_row(row) if row else None


def save_feedback(user_id, record_date, data, db_path=None):
    with _db(db_path) as conn:
        row = conn.execute(
            "SELECT data_json FROM feedback WHERE user_id=? AND record_date=?",
            (user_id, str(record_date)),
        ).fetchone()
        merged = {}
        if row:
            try:
                merged = json.loads(row["data_json"] or "{}")
            except Exception:
                pass
        merged.update(data)
        merged["date"] = str(record_date)
        conn.execute(
            """INSERT INTO feedback(user_id,record_date,data_json,updated_at)
            VALUES(?,?,?,?) ON CONFLICT(user_id,record_date) DO UPDATE SET
            data_json=excluded.data_json, updated_at=excluded.updated_at""",
            (user_id, str(record_date), json.dumps(merged, ensure_ascii=False), _now()),
        )


def get_feedback(user_id, db_path=None):
    with _db(db_path) as conn:
        rows = conn.execute(
            "SELECT data_json FROM feedback WHERE user_id=? ORDER BY record_date",
            (user_id,),
        ).fetchall()
    result = []
    for row in rows:
        try:
            result.append(json.loads(row["data_json"]))
        except Exception:
            continue
    return result


def save_assessment(user_id, record_date, result, db_path=None):
    with _db(db_path) as conn:
        conn.execute(
            "INSERT INTO assessments(user_id,record_date,result_json,created_at) VALUES(?,?,?,?)",
            (user_id, str(record_date), json.dumps(result, ensure_ascii=False), _now()),
        )


def get_latest_assessment(user_id, db_path=None):
    with _db(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM assessments WHERE user_id=? ORDER BY assessment_id DESC LIMIT 1",
            (user_id,),
        ).fetchone()
    if not row:
        return None
    result = dict(row)
    try:
        result["result"] = json.loads(result.pop("result_json") or "{}")
    except Exception:
        result["result"] = {}
    return result


def export_user_data(user_id, db_path=None):
    return {
        "user": get_user(user_id, db_path),
        "photos": [
            {k: v for k, v in p.items() if k != "stored_path"}
            for p in get_photos(user_id, db_path)
        ],
        "scans": get_scans(user_id, db_path),
        "feedback": get_feedback(user_id, db_path),
        "latest_assessment": get_latest_assessment(user_id, db_path),
        "exported_at": _now(),
        "note": "Photo bytes are not included in this JSON export.",
    }


def delete_user_data(user_id, db_path=None, upload_dir=None):
    with _db(db_path) as conn:
        for table in ["photos", "scans", "feedback", "assessments", "users"]:
            conn.execute(f"DELETE FROM {table} WHERE user_id=?", (user_id,))
    folder = Path(upload_dir or DEFAULT_UPLOAD_DIR) / user_id
    if folder.exists():
        shutil.rmtree(folder, ignore_errors=True)
