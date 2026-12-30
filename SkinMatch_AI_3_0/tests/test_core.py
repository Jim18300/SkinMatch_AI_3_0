from skinmatch.logic import compare
from skinmatch.sensor import figure
from skinmatch import database as db
import pytest


def rec(day, red, n):
    return dict(
        photo_date=day,
        file_hash=day,
        analysis=dict(red=red, spots=n, light=142, tone=134, scale=90),
    )


a = rec("2026-01-01", 25, 10)
m = rec("2026-02-01", 27, 9)


@pytest.mark.parametrize(
    "change,expected",
    [(-5, 0), (4.9, 0), (5, 1), (14.9, 1), (15, 2), (24.9, 2), (25, 3)],
)
def test_limits(change, expected):
    b = rec("2026-03-01", 25 + change, 9)
    assert compare(a, b, [a, m, b])[2:] == (expected, 10.0, True)


def test_guards():
    b = rec("2026-03-01", 25, 8)
    assert not compare(a, b, [a, m, b])[-1]
    assert compare(a, a, [a])[2] is None
    b["analysis"]["light"] = 199
    assert compare(a, b, [a, b])[0] == "light"
    b["file_hash"] = a["file_hash"]
    assert compare(a, b, [a, b])[0] == "repeat"


def test_mesh():
    assert len(figure([5, 4, 3, 2, 1]).data[0].x) == 468


def test_db(tmp_path):
    path = tmp_path / "db"
    db.init_db(path)
    u = db.create_user("test", path)
    v = db.create_user("test", path)
    args = (u, b"image", "f.jpg", "2026-01-01", "front", {}, path, tmp_path)
    assert not db.save_photo(*args)["duplicate"]
    assert db.save_photo(*args)["duplicate"]
    assert not db.get_photos(v, path)
    db.delete_user_data(u, path, tmp_path)
    assert not db.get_user(u, path)
