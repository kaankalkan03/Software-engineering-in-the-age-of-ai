import datetime

from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


def test_create_habit_empty_name_fails():
    r = client.post("/habits", json={"name": ""})
    assert r.status_code == 422
    r_whitespace = client.post("/habits", json={"name": "   \t\n "})
    assert r_whitespace.status_code == 422


def test_checkin_malformed_day_fails():
    hid = client.post("/habits", json={"name": "Meditate"}).json()["id"]
    for bad_day in [
        "not-a-date",
        "2026-13-45",
        "2026/09/22",
        "22-09-2026",
        "20260922",
        "2026-W38-2",
        "2026-9-2",
        "",
    ]:
        r = client.post(f"/habits/{hid}/checkin", json={"day": bad_day})
        assert r.status_code == 422
        errors = r.json().get("detail", [])
        assert any(
            "Malformed day value, expected YYYY-MM-DD" in err.get("msg", "")
            for err in errors
        )


def test_habit_summary_normal(monkeypatch):
    class MockDate(datetime.date):
        @classmethod
        def today(cls):
            return datetime.date.fromisoformat("2026-09-28")

    monkeypatch.setattr(main.datetime, "date", MockDate)
    hid = client.post("/habits", json={"name": "Running"}).json()["id"]
    client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-25"})
    client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-28"})

    r = client.get(f"/habits/{hid}/summary")
    assert r.status_code == 200
    assert r.json() == {"habit_id": hid, "count": 2}


def test_habit_summary_boundary_dates(monkeypatch):
    class MockDate(datetime.date):
        @classmethod
        def today(cls):
            return datetime.date.fromisoformat("2026-09-28")

    monkeypatch.setattr(main.datetime, "date", MockDate)
    hid = client.post("/habits", json={"name": "Meditation"}).json()["id"]
    today = "2026-09-28"
    start_date = "2026-09-22"  # 6 days before 2026-09-28 (included)
    older_date = "2026-09-21"  # 7 days before 2026-09-28 (excluded)
    future_date = "2026-09-29"  # future date (excluded)

    client.post(f"/habits/{hid}/checkin", json={"day": start_date})
    client.post(f"/habits/{hid}/checkin", json={"day": today})
    client.post(f"/habits/{hid}/checkin", json={"day": older_date})
    client.post(f"/habits/{hid}/checkin", json={"day": future_date})

    r = client.get(f"/habits/{hid}/summary")
    assert r.status_code == 200
    assert r.json() == {"habit_id": hid, "count": 2}


def test_habit_summary_zero_checkins(monkeypatch):
    class MockDate(datetime.date):
        @classmethod
        def today(cls):
            return datetime.date.fromisoformat("2026-09-28")

    monkeypatch.setattr(main.datetime, "date", MockDate)
    hid = client.post("/habits", json={"name": "Reading"}).json()["id"]
    r = client.get(f"/habits/{hid}/summary")
    assert r.status_code == 200
    assert r.json() == {"habit_id": hid, "count": 0}


def test_summary_unknown_habit_404(monkeypatch):
    class MockDate(datetime.date):
        @classmethod
        def today(cls):
            return datetime.date.fromisoformat("2026-09-28")

    monkeypatch.setattr(main.datetime, "date", MockDate)
    r = client.get("/habits/99999/summary")
    assert r.status_code == 404
    assert r.json()["detail"] == "unknown habit"
