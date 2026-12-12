# Data Explorer — MCP Server (Week 5 Assignment)

A `FastMCP` server over the open, no-key **[mledoze/countries](https://github.com/mledoze/countries)** dataset (the data REST Countries was built on). Exposes tools for searching countries and retrieving detailed country information over **STDIO transport**.

---

## Features
- **`search_countries(query, limit)`**: Search countries by common or official name with configurable result limits.
- **`get_country_details(name)`**: Retrieve comprehensive details for a specific country including currencies, official languages, land borders, flag SVG URL, capital city, region, and subregion.
- **Robust Error Handling & Hardening**: Fully hardened against empty/invalid inputs, network timeouts, upstream HTTP errors, and no-result cases, returning clean structured error responses.
- **Caching**: Efficient in-memory caching of the upstream dataset on first request.

---

## Installation

Ensure Python 3.10+ is installed, then install dependencies:

```bash
pip install -r requirements.txt
```

---

## Execution

Run the MCP server (communicates via STDIO):

```bash
python server.py
```

---

## MCP Client Registration

To register the `data-explorer` server in an MCP client (such as Claude Desktop or an MCP-aware IDE / Gemini CLI config), add the following entry to your MCP configuration file:

```json
{
  "mcpServers": {
    "data-explorer": {
      "command": "python",
      "args": ["C:/path/to/server.py"]
    }
  }
}
```

---

## Tool Parameters & Documentation

### 1. `search_countries`
Search countries by name.
- **Parameters**:
  - `query` (string, required): Search term for country name (common or official).
  - `limit` (integer, optional, default: `5`): Maximum number of search results to return.
- **Returns**: `list[dict]` of matching countries (`name`, `capital`, `region`, `subregion`), or error dict `[{"error": "..."}]` if invalid/failed.

### 2. `get_country_details`
Retrieve detailed profile information for a specific country.
- **Parameters**:
  - `name` (string, required): Exact or partial name of the country.
- **Returns**: `dict` containing:
  - `name` (string): Common name.
  - `official_name` (string): Official name.
  - `cca3` (string): 3-letter country code.
  - `capital` (string | null): Capital city.
  - `region` (string): Geographic region.
  - `subregion` (string): Geographic subregion.
  - `currencies` (dict): Dictionary of currency codes and details.
  - `languages` (dict): Dictionary of language codes and names.
  - `borders` (list[string]): List of neighboring country cca3 codes.
  - `flag_url` (string): URL to the country's SVG flag.
  - Or `{"error": "..."}` if invalid, not found, or request failed.

---

## Example Inputs & Outputs

### Example 1: Search Countries
- **Input**: `query="Japan", limit=1`
- **Output**:
```json
[
  {
    "name": "Japan",
    "capital": "Tokyo",
    "region": "Asia",
    "subregion": "Eastern Asia"
  }
]
```

### Example 2: Get Country Details
- **Input**: `name="Japan"`
- **Output**:
```json
{
  "name": "Japan",
  "official_name": "Japan",
  "cca3": "JPN",
  "capital": "Tokyo",
  "region": "Asia",
  "subregion": "Eastern Asia",
  "currencies": {
    "JPY": {
      "name": "Japanese yen",
      "symbol": "¥"
    }
  },
  "languages": {
    "jpn": "Japanese"
  },
  "borders": [],
  "flag_url": "https://raw.githubusercontent.com/mledoze/countries/master/data/JPN.svg"
}
```

### Example 3: Invalid Input / Error Case
- **Input**: `get_country_details(name="")`
- **Output**:
```json
{
  "error": "name must not be empty or invalid"
}
```
