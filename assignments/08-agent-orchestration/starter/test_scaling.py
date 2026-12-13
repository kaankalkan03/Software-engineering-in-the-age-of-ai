from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_scaling_success():
    r = client.post(
        "/recipes",
        json={
            "title": "Scaling Recipe",
            "ingredients": ["200 g flour", "1 cup milk", "2 eggs", "pinch of salt"],
            "tags": ["baking"],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled?factor=2")
    assert res.status_code == 200
    data = res.json()
    assert data["title"] == "Scaling Recipe"
    assert data["ingredients"] == ["400 g flour", "2 cup milk", "4 eggs", "pinch of salt"]


def test_scaling_float_factor():
    r = client.post(
        "/recipes",
        json={
            "title": "Float Scaling",
            "ingredients": ["100 g sugar", "0.5 tsp vanilla"],
            "tags": ["dessert"],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled?factor=1.5")
    assert res.status_code == 200
    data = res.json()
    assert data["ingredients"] == ["150 g sugar", "0.75 tsp vanilla"]


def test_scaling_fractions():
    r = client.post(
        "/recipes",
        json={
            "title": "Fraction Scaling",
            "ingredients": ["1/2 cup milk", "3/4 tsp salt", "1/4 tsp baking soda"],
            "tags": ["baking"],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled?factor=2")
    assert res.status_code == 200
    data = res.json()
    assert data["ingredients"] == ["1 cup milk", "1.5 tsp salt", "0.5 tsp baking soda"]


def test_scaling_ranges():
    r = client.post(
        "/recipes",
        json={
            "title": "Range Scaling",
            "ingredients": ["1-2 apples", "3 to 4 oranges", "1/2-1 cup water"],
            "tags": ["fruits"],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled?factor=2")
    assert res.status_code == 200
    data = res.json()
    assert data["ingredients"] == ["2-4 apples", "6 to 8 oranges", "1-2 cup water"]


def test_scaling_default_factor():
    r = client.post(
        "/recipes",
        json={
            "title": "Default Factor Recipe",
            "ingredients": ["200 g flour"],
            "tags": [],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled")
    assert res.status_code == 200
    data = res.json()
    assert data["ingredients"] == ["200 g flour"]


def test_scaling_non_finite_factors():
    r = client.post(
        "/recipes",
        json={
            "title": "Non-finite Test",
            "ingredients": ["100 g flour"],
            "tags": [],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    for bad_factor in ["inf", "-inf", "nan", "NaN", "INFINITY"]:
        res = client.get(f"/recipes/{rid}/scaled?factor={bad_factor}")
        assert res.status_code == 400
        assert res.json()["detail"] == "invalid factor format"


def test_scaling_unknown_recipe():
    res = client.get("/recipes/99999/scaled?factor=2")
    assert res.status_code == 404
    assert res.json()["detail"] == "unknown recipe"


def test_scaling_invalid_factor():
    r = client.post(
        "/recipes",
        json={
            "title": "Invalid Factor Test",
            "ingredients": ["100 g butter"],
            "tags": [],
        },
    )
    assert r.status_code == 200
    rid = r.json()["id"]

    res = client.get(f"/recipes/{rid}/scaled?factor=abc")
    assert res.status_code in (400, 422)

    res2 = client.get(f"/recipes/{rid}/scaled?factor=-1")
    assert res2.status_code == 400
    assert res2.json()["detail"] == "invalid factor format"
