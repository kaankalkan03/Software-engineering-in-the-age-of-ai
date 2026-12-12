"""Data Explorer — MCP server for Week 5.

Wraps an open country dataset and exposes it to an agent as MCP tools over STDIO.
"""
import httpx
from mcp.server.fastmcp import FastMCP

DATA_URL = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
FLAG_URL = "https://raw.githubusercontent.com/mledoze/countries/master/data/{cca3}.svg"

mcp = FastMCP("data-explorer")

_countries: list[dict] | None = None  # in-memory cache of the dataset


def load_countries() -> list[dict]:
    """Download the dataset once and cache it. Raises httpx.HTTPError on failure."""
    global _countries
    if _countries is None:
        resp = httpx.get(DATA_URL, timeout=30, follow_redirects=True)
        resp.raise_for_status()
        _countries = resp.json()
    return _countries


@mcp.tool()
def search_countries(query: str, limit: int = 5) -> list[dict]:
    """Search countries by name. Returns a list of {name, capital, region, subregion}.

    Args:
        query: Search term for country name.
        limit: Maximum number of results to return (default 5).
    """
    if not isinstance(query, str) or not query.strip():
        return [{"error": "query must not be empty or invalid"}]
    
    try:
        limit = int(limit)
        if limit <= 0:
            limit = 5
    except (TypeError, ValueError):
        limit = 5

    try:
        countries = load_countries()
    except (httpx.HTTPError, httpx.TimeoutException) as exc:
        return [{"error": f"upstream request failed: {exc}"}]

    q = query.strip().lower()
    matches = [
        c for c in countries
        if q in c["name"]["common"].lower() or q in c["name"]["official"].lower()
    ]
    
    results = []
    for c in matches[:limit]:
        results.append(
            {
                "name": c["name"]["common"],
                "capital": (c.get("capital") or [None])[0],
                "region": c.get("region"),
                "subregion": c.get("subregion"),
            }
        )
    return results


@mcp.tool()
def get_country_details(name: str) -> dict:
    """Get detailed information for a specific country by name.
    
    Returns currencies, languages, borders, flag URL, capital, region, and subregion.

    Args:
        name: Exact or partial name of the country.
    """
    if not isinstance(name, str) or not name.strip():
        return {"error": "name must not be empty or invalid"}

    try:
        countries = load_countries()
    except (httpx.HTTPError, httpx.TimeoutException) as exc:
        return {"error": f"upstream request failed: {exc}"}

    q = name.strip().lower()
    
    # 1. Try exact match on common or official name
    match = None
    for c in countries:
        if c["name"]["common"].lower() == q or c["name"]["official"].lower() == q:
            match = c
            break
            
    # 2. If no exact match, try substring match
    if not match:
        for c in countries:
            if q in c["name"]["common"].lower() or q in c["name"]["official"].lower():
                match = c
                break

    if not match:
        return {"error": f"country not found: {name}"}

    cca3 = match.get("cca3")
    flag_url = FLAG_URL.format(cca3=cca3) if cca3 else None

    return {
        "name": match["name"]["common"],
        "official_name": match["name"]["official"],
        "cca3": cca3,
        "capital": (match.get("capital") or [None])[0],
        "region": match.get("region"),
        "subregion": match.get("subregion"),
        "currencies": match.get("currencies") or {},
        "languages": match.get("languages") or {},
        "borders": match.get("borders") or [],
        "flag_url": flag_url,
    }


if __name__ == "__main__":
    mcp.run()
