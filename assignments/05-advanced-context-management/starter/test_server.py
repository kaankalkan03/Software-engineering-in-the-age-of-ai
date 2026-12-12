import pytest
import httpx
from server import search_countries, get_country_details, load_countries

def test_search_countries_valid():
    results = search_countries("Germany", limit=1)
    assert isinstance(results, list)
    assert len(results) == 1
    assert results[0]["name"] == "Germany"
    assert "capital" in results[0]
    assert "region" in results[0]

def test_search_countries_empty_query():
    results = search_countries("")
    assert results == [{"error": "query must not be empty or invalid"}]

    results_spaces = search_countries("   ")
    assert results_spaces == [{"error": "query must not be empty or invalid"}]

def test_search_countries_invalid_type():
    results = search_countries(None) # type: ignore
    assert results == [{"error": "query must not be empty or invalid"}]

def test_search_countries_no_results():
    results = search_countries("NonExistentCountryXYZ123")
    assert results == []

def test_get_country_details_valid():
    details = get_country_details("Japan")
    assert isinstance(details, dict)
    assert "error" not in details
    assert details["name"] == "Japan"
    assert "currencies" in details
    assert "languages" in details
    assert "borders" in details
    assert "flag_url" in details
    assert "JPN" in details["flag_url"]

def test_get_country_details_empty_input():
    res = get_country_details("")
    assert res == {"error": "name must not be empty or invalid"}

    res_spaces = get_country_details("   ")
    assert res_spaces == {"error": "name must not be empty or invalid"}

def test_get_country_details_invalid_type():
    res = get_country_details(123) # type: ignore
    assert res == {"error": "name must not be empty or invalid"}

def test_get_country_details_no_result():
    res = get_country_details("AtlantisIslands999")
    assert res == {"error": "country not found: AtlantisIslands999"}

def test_upstream_error_handling(monkeypatch):
    def mock_get(*args, **kwargs):
        raise httpx.HTTPError("Simulated network failure")

    monkeypatch.setattr(httpx, "get", mock_get)
    # Reset cache to force reload
    import server
    server._countries = None

    res_search = search_countries("France")
    assert res_search == [{"error": "upstream request failed: Simulated network failure"}]

    # Reset cache again
    server._countries = None
    res_details = get_country_details("France")
    assert res_details == {"error": "upstream request failed: Simulated network failure"}

    # Restore cache variable state
    server._countries = None
