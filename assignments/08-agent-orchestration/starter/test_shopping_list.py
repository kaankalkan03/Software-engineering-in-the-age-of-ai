from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_shopping_list_success():
    r1 = client.post(
        "/recipes",
        json={"title": "Recipe 1", "ingredients": ["flour", "sugar", "milk"], "tags": []},
    )
    r2 = client.post(
        "/recipes",
        json={"title": "Recipe 2", "ingredients": ["milk", "eggs", "flour"], "tags": []},
    )
    id1 = r1.json()["id"]
    id2 = r2.json()["id"]

    res = client.get(f"/shopping-list?ids={id1},{id2}")
    assert res.status_code == 200
    assert res.json() == ["flour", "sugar", "milk", "eggs"]


def test_shopping_list_duplicate_ids():
    r1 = client.post(
        "/recipes",
        json={"title": "Recipe A", "ingredients": ["salt", "pepper"], "tags": []},
    )
    id1 = r1.json()["id"]

    res = client.get(f"/shopping-list?ids={id1},{id1}")
    assert res.status_code == 200
    assert res.json() == ["salt", "pepper"]


def test_shopping_list_unknown_recipe():
    r = client.post(
        "/recipes",
        json={"title": "Recipe B", "ingredients": ["water"], "tags": []},
    )
    id1 = r.json()["id"]

    res = client.get(f"/shopping-list?ids={id1},99999")
    assert res.status_code == 404
    assert res.json()["detail"] == "unknown recipe"


def test_shopping_list_invalid_input():
    res = client.get("/shopping-list?ids=abc")
    assert res.status_code == 400
    assert res.json()["detail"] == "invalid id format"

    res2 = client.get("/shopping-list?ids=1,foo")
    assert res2.status_code == 400
    assert res2.json()["detail"] == "invalid id format"


def test_shopping_list_empty():
    res = client.get("/shopping-list")
    assert res.status_code == 200
    assert res.json() == []

    res2 = client.get("/shopping-list?ids=")
    assert res2.status_code == 200
    assert res2.json() == []
