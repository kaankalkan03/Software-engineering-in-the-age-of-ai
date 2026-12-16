# User Interface Contract

## Quote area

- Show exactly one quote from the built-in collection.
- Show the author when present; omit attribution when absent.
- Provide a control named "New quote". It selects a different quote when an
  alternative exists. If there is no alternative, explain that state without
  presenting the same quote as new.

## Favorite controls and list

- Provide a clearly labeled control to add or remove the displayed quote from
  favorites and expose whether it is currently saved.
- Show saved quotes in a favorites area, with a way to remove each one.
- Show a clear empty state when no favorites exist.
- Do not show a quote as saved or removed unless the corresponding storage
  operation succeeds.

## Status and accessibility

- Clearly report when favorite data cannot be read or a requested save/removal
  fails.
- Use semantic controls with accessible names and keyboard interaction.
- Announce status and error feedback to assistive technology.

## Runtime boundaries

- Quote selection uses the built-in collection.
- Favorite state uses browser `localStorage`.
- The page requires no sign-in or backend service. After page assets load,
  quote and favorite interactions issue no network requests.
