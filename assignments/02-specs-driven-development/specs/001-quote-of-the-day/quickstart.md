# Quickstart: Quote of the Day

## Prerequisites

- A modern evergreen browser.
- Python 3 for a local static-file server during validation. This server only
  serves files; it is not an application backend.

## Run locally

1. From the repository root, start a static server:

   ```powershell
   py -3.12 -m http.server 8000
   ```

2. Open `http://localhost:8000/` in the browser.
3. Open `http://localhost:8000/tests/test.html` to run the browser checks.

No package installation, sign-in, backend service, or external data source is
required.

## Validation scenarios

1. **Initial quote**: Reload the page. Confirm exactly one quote from the
   built-in collection is shown and any available author is displayed.
2. **New quote**: Activate "New quote". Confirm a different built-in quote is
   shown, and repeat to check the no-alternative message when applicable.
3. **Save and reload**: Favorite the displayed quote. Confirm it appears in the
   favorites area, reload the page, and confirm it remains available.
4. **Remove favorite**: Remove a saved quote. Confirm it disappears and stays
   removed after reload.
5. **No duplicate favorites**: Save the same quote more than once. Confirm it
   appears only once in the favorites area.
6. **No feature requests**: After the page and its static assets have loaded,
   clear the browser's network log. Change quotes and add/remove favorites.
   Confirm those actions produce zero network requests.
7. **Storage failure**: In a browser context where storage is blocked, attempt
   a favorite change. Confirm the page reports that it was not saved and does
   not display a success state.

The static-file requests used to open the page and test runner are separate
from application behavior. The no-request check applies to quote selection
and favorite operations.
