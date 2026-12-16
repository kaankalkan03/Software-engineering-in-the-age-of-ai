# Data Model: Quote of the Day

## Quote

Represents one immutable entry in the built-in collection.

| Field | Type | Constraints |
|---|---|---|
| `id` | String | Required, stable, unique within the collection |
| `text` | String | Required; MUST contain non-whitespace text |
| `author` | String or absent | Optional; when present, MUST contain non-whitespace text |

The collection MUST contain at least two quotes so the "New quote" action can
select a different entry. Quote text and author data are shipped with the page;
they are not fetched or modified at runtime.

## Favorite

Represents a visitor's saved reference to a quote.

| Field | Type | Constraints |
|---|---|---|
| `quoteId` | String | MUST identify an entry in the built-in quote collection |

Favorite IDs MUST be unique. The displayed favorite content is resolved from
the built-in quote collection rather than duplicated in saved state.

## Persisted Representation

- Storage: browser `localStorage`.
- Key: `quote-of-the-day:favorites:v1`.
- Value: JSON-serialized array of `quoteId` strings.
- Scope: the current browser origin and device; no account or cross-device sync.

On read, the application validates the JSON shape, IDs, and uniqueness before
showing saved favorites. If storage access or data parsing fails, the page
reports that favorites are unavailable instead of silently claiming they were
loaded. On a write failure, the saved state MUST remain unchanged in the UI and
the page MUST report that the requested change was not saved.

## State Transitions

1. **Page load**: select one quote from the built-in collection and load the
   saved favorite IDs.
2. **New quote**: select an entry other than the current quote when an
   alternative exists; otherwise explain that no alternative is available.
3. **Add favorite**: if the quote ID is not saved, persist the updated unique
   ID array before showing the quote as saved.
4. **Remove favorite**: persist the array without that ID before removing the
   quote from the saved list or clearing its saved state.
