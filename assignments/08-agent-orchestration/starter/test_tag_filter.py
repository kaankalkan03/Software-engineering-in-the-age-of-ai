from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_tag_filter_success():
    client.post(
        "/recipes",
        json={"title": "Omelette Filter Test", "ingredients": ["eggs", "salt"], "tags": ["unique-breakfast", "unique-quick"]},
    )
    client.post(
        "/recipes",
        json={"title": "Spaghetti Filter Test", "ingredients": ["pasta", "tomato sauce"], "tags": ["unique-dinner"]},
    )
    
    # Filter by unique-breakfast
    r = client.get("/recipes?tag=unique-breakfast")
    assert r.status_code == 200
    recipes = r.json()
    assert len(recipes) == 1
    assert recipes[0]["title"] == "Omelette Filter Test"
    assert "unique-breakfast" in recipes[0]["tags"]


def test_tag_filter_no_results():
    # Filter by a tag that does not exist
    r = client.get("/recipes?tag=nonexistenttag12345")
    assert r.status_code == 200
    assert r.json() == []


def test_list_recipes_no_tag_preserved():
    client.post(
        "/recipes",
        json={"title": "Omelette Filter Test", "ingredients": ["eggs", "salt"], "tags": ["unique-breakfast", "unique-quick"]},
    )
    client.post(
        "/recipes",
        json={"title": "Spaghetti Filter Test", "ingredients": ["pasta", "tomato sauce"], "tags": ["unique-dinner"]},
    )
    # Without tag query param, should return all recipes
    r = client.get("/recipes")
    assert r.status_code == 200
    recipes = r.json()
    titles = [rec["title"] for rec in recipes]
    assert "Omelette Filter Test" in titles
    assert "Spaghetti Filter Test" in titles


def test_tag_filter_multiple_matching_tags():
    client.post(
        "/recipes",
        json={"title": "Omelette Filter Test", "ingredients": ["eggs", "salt"], "tags": ["unique-breakfast", "unique-quick"]},
    )
    client.post(
        "/recipes",
        json={"title": "Spaghetti Filter Test", "ingredients": ["pasta", "tomato sauce"], "tags": ["unique-dinner"]},
    )
    client.post(
        "/recipes",
        json={"title": "Quick Toast Filter Test", "ingredients": ["bread", "butter"], "tags": ["unique-breakfast", "unique-quick"]},
    )
    
    r = client.get("/recipes?tag=unique-quick")
    assert r.status_code == 200
    recipes = r.json()
    titles = [rec["title"] for rec in recipes]
    assert "Omelette Filter Test" in titles
    assert "Quick Toast Filter Test" in titles
    assert "Spaghetti Filter Test" not in titles
