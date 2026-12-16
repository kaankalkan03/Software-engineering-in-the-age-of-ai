(() => {
  const statusElement = document.getElementById("status-message");
  const quoteTextElement = document.getElementById("quote-text");
  const quoteAuthorElement = document.getElementById("quote-author");
  const quotes = Object.freeze([
    Object.freeze({
      id: "small-steps",
      text: "A small step taken with care can open a wider path.",
    }),
    Object.freeze({
      id: "begin-where-you-are",
      text: "Begin where you are. Use what you have. Do what you can.",
    }),
    Object.freeze({
      id: "friendship",
      text: "The only way to have a friend is to be one.",
      author: "Ralph Waldo Emerson",
    }),
    Object.freeze({
      id: "well-done",
      text: "Well done is better than well said.",
      author: "Benjamin Franklin",
    }),
    Object.freeze({
      id: "attention",
      text: "Attention is the quiet beginning of every change.",
    }),
  ]);
  const favoriteStorageKey = "quote-of-the-day:favorites:v1";
  const quoteIds = new Set(quotes.map((quote) => quote.id));
  const newQuoteButton = document.getElementById("new-quote");
  const favoriteButton = document.getElementById("favorite-current");
  const favoritesListElement = document.getElementById("favorites-list");
  const favoritesEmptyElement = document.getElementById("favorites-empty");
  let currentQuote;
  let favoriteIds = readFavoriteIds();

  function announce(message, state = "info") {
    statusElement.textContent = message;
    statusElement.dataset.state = state;
  }

  function readFavoriteIds() {
    let serialized;
    try {
      serialized = window.localStorage.getItem(favoriteStorageKey);
    } catch (error) {
      announce("Saved favorites are unavailable because browser storage could not be read.", "error");
      return [];
    }

    if (serialized === null) {
      return [];
    }

    let storedIds;
    try {
      storedIds = JSON.parse(serialized);
    } catch (error) {
      announce("Saved favorites are unavailable because their stored data is invalid.", "error");
      return [];
    }

    const validIds =
      Array.isArray(storedIds) &&
      storedIds.every((id) => typeof id === "string" && quoteIds.has(id)) &&
      new Set(storedIds).size === storedIds.length;
    if (!validIds) {
      announce("Saved favorites are unavailable because their stored data is invalid.", "error");
      return [];
    }

    return storedIds;
  }

  function writeFavoriteIds(nextIds, failureMessage = "Could not save your favorite. The change was not saved.") {
    try {
      window.localStorage.setItem(favoriteStorageKey, JSON.stringify(nextIds));
    } catch (error) {
      announce(failureMessage, "error");
      return false;
    }

    favoriteIds = nextIds;
    return true;
  }

  function updateFavoriteButton() {
    const isFavorite = favoriteIds.includes(currentQuote.id);
    favoriteButton.setAttribute("aria-pressed", String(isFavorite));
    favoriteButton.textContent = isFavorite ? "Remove from favorites" : "Add to favorites";
  }

  function renderFavorites() {
    const items = favoriteIds.map((id) => {
      const quote = quotes.find((entry) => entry.id === id);
      const item = document.createElement("li");
      item.className = "favorite-item";
      item.dataset.favoriteId = quote.id;

      const content = document.createElement("div");
      const text = document.createElement("p");
      text.className = "favorite-quote";
      text.textContent = `"${quote.text}"`;
      content.append(text);

      if (quote.author) {
        const author = document.createElement("span");
        author.className = "favorite-author";
        author.textContent = quote.author;
        content.append(author);
      }

      const removeButton = document.createElement("button");
      removeButton.className = "remove-favorite";
      removeButton.type = "button";
      removeButton.dataset.removeFavorite = quote.id;
      removeButton.setAttribute("aria-label", `Remove favorite: ${quote.text}`);
      removeButton.textContent = "Remove";

      item.append(content, removeButton);
      return item;
    });

    favoritesListElement.replaceChildren(...items);
    favoritesEmptyElement.hidden = items.length > 0;
  }

  function renderQuote(quote) {
    currentQuote = quote;
    quoteTextElement.textContent = quote.text;
    quoteTextElement.dataset.quoteId = quote.id;
    quoteAuthorElement.textContent = quote.author || "";
    quoteAuthorElement.hidden = !quote.author;
    updateFavoriteButton();
  }

  function showDifferentQuote() {
    const alternatives = quotes.filter((quote) => quote.id !== currentQuote.id);
    if (alternatives.length === 0) {
      announce("No other quote is available.");
      return;
    }

    renderQuote(alternatives[Math.floor(Math.random() * alternatives.length)]);
    announce("");
  }

  function toggleCurrentFavorite() {
    const isFavorite = favoriteIds.includes(currentQuote.id);
    const nextIds = isFavorite
      ? favoriteIds.filter((id) => id !== currentQuote.id)
      : [...favoriteIds, currentQuote.id];
    const failureMessage = isFavorite
      ? "Could not remove your favorite. The change was not saved."
      : "Could not save your favorite. The change was not saved.";
    if (!writeFavoriteIds(nextIds, failureMessage)) {
      return;
    }

    updateFavoriteButton();
    renderFavorites();
    announce(isFavorite ? "Removed from favorites." : "Added to favorites.");
  }

  function removeFavoriteFromList(event) {
    const button = event.target instanceof Element
      ? event.target.closest("[data-remove-favorite]")
      : null;
    if (!button || !favoritesListElement.contains(button)) {
      return;
    }

    const quoteId = button.dataset.removeFavorite;
    const nextIds = favoriteIds.filter((id) => id !== quoteId);
    if (
      nextIds.length === favoriteIds.length ||
      !writeFavoriteIds(nextIds, "Could not remove your favorite. The change was not saved.")
    ) {
      return;
    }

    renderFavorites();
    if (currentQuote.id === quoteId) {
      updateFavoriteButton();
    }
    announce("Removed from favorites.");
  }

  renderFavorites();
  renderQuote(quotes[Math.floor(Math.random() * quotes.length)]);
  newQuoteButton.addEventListener("click", showDifferentQuote);
  favoriteButton.addEventListener("click", toggleCurrentFavorite);
  favoritesListElement.addEventListener("click", removeFavoriteFromList);
  window.quoteApp = { announce };
})();
