import sys
from pathlib import Path

# Ensure parent directory is in sys.path for importing main
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from main import DB_PATH, app, init_db


@pytest.fixture(autouse=True)
def clean_db():
    import sqlite3
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("DELETE FROM links")
            conn.commit()
    yield


client = TestClient(app)


def test_shorten_and_redirect():
    r = client.post("/shorten", json={"url": "https://example.com"})
    assert r.status_code == 200
    code = r.json()["code"]
    assert code
    r2 = client.get(f"/{code}", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.com"


def test_rejects_bad_url():
    r = client.post("/shorten", json={"url": "ftp://nope"})
    assert r.status_code == 400


def test_unknown_code_404():
    r = client.get("/does-not-exist", follow_redirects=False)
    assert r.status_code == 404


def test_shorten_with_custom_alias():
    r = client.post("/shorten", json={"url": "https://example.org", "alias": "my-custom-alias"})
    assert r.status_code == 200
    assert r.json()["code"] == "my-custom-alias"
    assert r.json()["short_url"] == "/my-custom-alias"

    r2 = client.get("/my-custom-alias", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.org"


def test_shorten_duplicate_alias_conflict():
    r1 = client.post("/shorten", json={"url": "https://example.com", "alias": "shared-alias"})
    assert r1.status_code == 200

    r2 = client.post("/shorten", json={"url": "https://example.org", "alias": "shared-alias"})
    assert r2.status_code == 409
    assert r2.json()["detail"] == "alias already taken"


def test_empty_alias_rejected():
    r = client.post("/shorten", json={"url": "https://example.com", "alias": "   "})
    assert r.status_code == 400
