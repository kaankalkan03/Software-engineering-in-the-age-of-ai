from fastapi.testclient import TestClient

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
