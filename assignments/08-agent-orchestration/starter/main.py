"""Recipe Box — starter app for Week 8.

A tiny FastAPI service for recipes and tags, with a static frontend. Use it as the
playground for concurrent multi-agent work and a generator-critic loop.

Run:
    pip install -r requirements.txt
    uvicorn main:app --reload
    # open http://localhost:8000/
Test:
    pytest
"""
import json
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

BASE = Path(__file__).parent
DB_PATH = BASE / "recipes.db"

app = FastAPI(title="Recipe Box")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(get_db()) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS recipes (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                ingredients TEXT NOT NULL,  -- JSON list of strings
                tags        TEXT NOT NULL   -- JSON list of strings
            )"""
        )
        conn.commit()


init_db()


class RecipeIn(BaseModel):
    title: str
    ingredients: list[str] = []
    tags: list[str] = []


def _row_to_recipe(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": json.loads(row["ingredients"]),
        "tags": json.loads(row["tags"]),
    }


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


@app.post("/recipes")
def create_recipe(recipe: RecipeIn):
    with closing(get_db()) as conn:
        cur = conn.execute(
            "INSERT INTO recipes (title, ingredients, tags) VALUES (?, ?, ?)",
            (recipe.title, json.dumps(recipe.ingredients), json.dumps(recipe.tags)),
        )
        conn.commit()
        rid = cur.lastrowid
    return {"id": rid, **recipe.model_dump()}


@app.get("/recipes")
def list_recipes(tag: str | None = None):
    with closing(get_db()) as conn:
        rows = conn.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    recipes = [_row_to_recipe(r) for r in rows]
    if tag is not None:
        recipes = [r for r in recipes if tag in r["tags"]]
    return recipes


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    with closing(get_db()) as conn:
        row = conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="unknown recipe")
    return _row_to_recipe(row)


@app.get("/shopping-list")
def get_shopping_list(ids: str = ""):
    if not ids.strip():
        return []

    raw_ids = ids.split(",")
    recipe_ids = []
    for raw_id in raw_ids:
        raw_id = raw_id.strip()
        if not raw_id:
            continue
        try:
            recipe_ids.append(int(raw_id))
        except ValueError:
            raise HTTPException(status_code=400, detail="invalid id format")

    if not recipe_ids:
        return []

    with closing(get_db()) as conn:
        placeholders = ",".join("?" for _ in recipe_ids)
        rows = conn.execute(
            f"SELECT * FROM recipes WHERE id IN ({placeholders})",
            recipe_ids,
        ).fetchall()

    found_recipes = {_row_to_recipe(r)["id"]: _row_to_recipe(r) for r in rows}

    for rid in recipe_ids:
        if rid not in found_recipes:
            raise HTTPException(status_code=404, detail="unknown recipe")

    ingredients = []
    seen = set()
    for rid in recipe_ids:
        recipe = found_recipes[rid]
        for ing in recipe["ingredients"]:
            if ing not in seen:
                seen.add(ing)
                ingredients.append(ing)

    return ingredients


def parse_number(s: str) -> float:
    s = s.strip()
    if "/" in s:
        parts = s.split("/")
        if len(parts) == 2:
            return float(parts[0]) / float(parts[1])
    return float(s)


def format_number(val: float) -> str:
    if val.is_integer():
        return str(int(val))
    else:
        return str(round(val, 2))


@app.get("/recipes/{recipe_id}/scaled")
def get_scaled_recipe(recipe_id: int, factor: float = 1.0):
    try:
        f = float(factor)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="invalid factor format")

    if not math.isfinite(f) or f <= 0:
        raise HTTPException(status_code=400, detail="invalid factor format")

    with closing(get_db()) as conn:
        row = conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="unknown recipe")

    recipe = _row_to_recipe(row)
    scaled_ingredients = []

    range_regex = re.compile(r"^(\d*\.?\d+(?:/\d+)?)\s*(-|\bto\b)\s*(\d*\.?\d+(?:/\d+)?)(.*)", re.IGNORECASE)
    single_regex = re.compile(r"^(\d+/\d+|\d*\.?\d+)(.*)")

    for ing in recipe["ingredients"]:
        ing_stripped = ing.strip()
        range_match = range_regex.match(ing_stripped)
        if range_match:
            try:
                low = parse_number(range_match.group(1)) * f
                sep = range_match.group(2)
                high = parse_number(range_match.group(3)) * f
                rest = range_match.group(4)
                sep_formatted = " to " if sep.lower() == "to" else sep
                scaled_ingredients.append(f"{format_number(low)}{sep_formatted}{format_number(high)}{rest}")
                continue
            except (ValueError, ZeroDivisionError):
                pass

        single_match = single_regex.match(ing_stripped)
        if single_match:
            try:
                val = parse_number(single_match.group(1)) * f
                scaled_ingredients.append(f"{format_number(val)}{single_match.group(2)}")
                continue
            except (ValueError, ZeroDivisionError):
                pass

        scaled_ingredients.append(ing)

    recipe["ingredients"] = scaled_ingredients
    return recipe


