# Research: Quote of the Day

## Decisions

### Browser-only implementation

- **Decision**: Use plain HTML, CSS, and browser-native JavaScript. Keep the
  quote collection in the application and make no feature-data requests.
- **Rationale**: This follows the user's explicit stack and no-backend
  constraints while keeping quote selection available without a service.
- **Alternatives considered**: A framework, remote quote API, or server-backed
  favorites were rejected because they add dependencies or violate the
  browser-only requirements.

### Favorites persistence and failure handling

- **Decision**: Store stable quote IDs as a JSON array under a versioned
  `localStorage` key. Validate loaded data against the built-in collection,
  prevent duplicate IDs, and report read/write failures to the visitor.
- **Rationale**: `localStorage` persists across browser sessions for the
  document's origin. It stores strings, so structured values require
  serialization. Access may fail with `SecurityError`, and writes may fail
  with `QuotaExceededError`; the UI must not claim that a failed write was
  saved.
- **Alternatives considered**: `sessionStorage` does not meet persistence
  across browser sessions. A backend is explicitly out of scope.

### Local validation origin

- **Decision**: Validate the page from a stable local origin, using a local
  static file server during development. The server only delivers static
  files; it provides no application backend or data API. Measure the no-request
  requirement after the page assets have loaded, during quote and favorite
  actions.
- **Rationale**: MDN notes that `localStorage` behavior for `file:` URLs is
  undefined and may vary between browsers. A stable origin makes reload and
  persistence checks reliable. The feature interactions themselves must still
  make zero network requests.
- **Alternatives considered**: Opening `index.html` directly with `file:`
  avoids a local server but relies on undefined storage behavior. A remote
  hosting service is unnecessary for validation and is not part of this design.

### Test approach

- **Decision**: Add a small browser-hosted test page and JavaScript checks with
  no third-party test framework. Supplement those checks with the quickstart
  acceptance scenarios and a browser network-panel check.
- **Rationale**: The repository has no application source, package manifest,
  or JavaScript test setup, and Node.js is unavailable in the planning
  environment. A browser test page matches the target runtime without adding
  project dependencies.
- **Alternatives considered**: Introducing a package manager, Node runtime, or
  browser automation framework would add setup not required by this small
  static page. Manual-only testing would not satisfy the constitution's
  requirement for focused automated tests.

## References

- MDN, [`Window.localStorage`](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage):
  origin scoping, persistence, `SecurityError`, and undefined `file:` URL
  behavior.
- MDN, [`Storage.setItem()`](https://developer.mozilla.org/en-US/docs/Web/API/Storage/setItem):
  string values, JSON serialization, and `QuotaExceededError`.
- WHATWG HTML Living Standard, [Web Storage](https://html.spec.whatwg.org/multipage/webstorage.html):
  normative browser storage behavior.
