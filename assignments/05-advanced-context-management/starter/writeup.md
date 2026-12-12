# Week 5 Assignment: Data Explorer MCP Server — Writeup

## 1. Overview
The `data-explorer` MCP server is a FastMCP-based implementation providing access to the open, no-key `mledoze/countries` dataset. It exposes robust tools for searching countries and retrieving comprehensive country profiles over STDIO transport, complete with in-memory caching and rigorous error handling.

---

## 2. Actual MCP Tool Calls & Results

### A. Successful Country Search (`search_countries`)
- **Tool Call**: `search_countries(query="Germany")`
- **Result**:
```json
{
  "name": "Germany",
  "capital": "Berlin",
  "region": "Europe",
  "subregion": "Western Europe"
}
```

### B. Successful Country Details (`get_country_details`)
- **Tool Call**: `get_country_details(name="Germany")`
- **Result**:
```json
{
  "name": "Germany",
  "official_name": "Federal Republic of Germany",
  "cca3": "DEU",
  "capital": "Berlin",
  "region": "Europe",
  "subregion": "Western Europe",
  "currencies": {
    "EUR": {
      "name": "Euro",
      "symbol": "€"
    }
  },
  "languages": {
    "deu": "German"
  },
  "borders": [
    "AUT",
    "BEL",
    "CZE",
    "DNK",
    "FRA",
    "LUX",
    "NLD",
    "POL",
    "CHE"
  ],
  "flag_url": "https://raw.githubusercontent.com/mledoze/countries/master/data/DEU.svg"
}
```

### C. Empty Query Error (`search_countries`)
- **Tool Call**: `search_countries(query="")`
- **Result**:
```json
{
  "error": "query must not be empty or invalid"
}
```

### D. Country Not Found Errors (`get_country_details`)
- **Tool Call**: `get_country_details(name="Turkey")`
- **Result**:
```json
{
  "error": "country not found: Turkey"
}
```

- **Tool Call**: `get_country_details(name="Atlantis")`
- **Result**:
```json
{
  "error": "country not found: Atlantis"
}
```

---

## 3. Error-Handling Strategy & Hardening
The server incorporates defense-in-depth error handling across input validation, network operations, and dataset loading:
- **Input Sanitization**: Checks for null types, non-string inputs, empty strings, and whitespace-only queries/names, immediately returning structured error dictionaries (`{"error": "..."}`) rather than throwing unhandled exceptions.
- **Upstream Resilience**: Encapsulates upstream dataset fetching (`httpx.get`) within try/except blocks to gracefully intercept network timeouts, connection drops, and HTTP status failures, returning clean upstream error reports.
- **Caching**: Implements thread-safe in-memory dataset caching (`_countries`) to minimize network roundtrips and ensure fast, reliable tool response times.

---

## 4. Test Suite Validation
Running the test suite (`pytest`) verifies all functionality across valid queries, edge cases, missing entries, and simulated network failures:
```
test_server.py .........                                                 [100%]
============================== 9 passed in 1.13s ===============================
```
All 9 test cases passed successfully.

---

## 5. Learning Reflection
Building and testing the `data-explorer` Model Context Protocol server highlighted the power of standardizing tool interfaces for AI agents via FastMCP and STDIO transport. Implementing robust input validation and upstream error handling ensured that edge cases—such as empty queries or non-existent geographic entities—fail gracefully with structured error messages rather than disrupting the agent session. Furthermore, leveraging in-memory caching combined with comprehensive test coverage demonstrated how production-grade resilience is crucial when integrating external data sources into AI-augmented workflows.
