(() => {
  const cases = [];
  const results = document.getElementById("test-results");
  const summary = document.getElementById("test-summary");
  const runButton = document.getElementById("run-tests");

  function assert(condition, message) {
    if (!condition) {
      throw new Error(message);
    }
  }

  async function withBlockedStorageApp(run) {
    const frame = document.createElement("iframe");
    frame.title = "Quote of the Day application with blocked storage";
    frame.srcdoc = `<!doctype html>
      <html lang="en">
        <body>
          <p id="status-message" role="status" aria-live="polite"></p>
          <p id="quote-text"></p>
          <footer id="quote-author" hidden></footer>
          <button id="new-quote" type="button">New quote</button>
          <button id="favorite-current" type="button"></button>
          <p id="favorites-empty"></p>
          <ul id="favorites-list"></ul>
          <script>Storage.prototype.getItem = function () { throw new DOMException("Storage is blocked.", "SecurityError"); };</script>
          <script src="../script.js"></script>
        </body>
      </html>`;
    document.body.append(frame);

    await new Promise((resolve, reject) => {
      frame.addEventListener("load", resolve, { once: true });
      frame.addEventListener("error", reject, { once: true });
    });

    try {
      return await run(frame.contentWindow, frame.contentDocument);
    } finally {
      frame.remove();
    }
  }

  async function withApp(run, initialFavorites = null) {
    window.localStorage.removeItem("quote-of-the-day:favorites:v1");
    if (initialFavorites !== null) {
      window.localStorage.setItem("quote-of-the-day:favorites:v1", initialFavorites);
    }

    const frame = document.createElement("iframe");
    frame.id = "app-frame";
    frame.title = "Quote of the Day application under test";
    frame.src = `../index.html?test=${Date.now()}-${Math.random()}`;
    document.body.append(frame);

    await new Promise((resolve, reject) => {
      frame.addEventListener("load", resolve, { once: true });
      frame.addEventListener("error", reject, { once: true });
    });

    try {
      return await run(frame.contentWindow, frame.contentDocument);
    } finally {
      frame.remove();
    }
  }

  function register(name, run) {
    cases.push({ name, run });
  }

  async function runAll() {
    runButton.disabled = true;
    results.replaceChildren();
    let passed = 0;

    for (const testCase of cases) {
      const item = document.createElement("li");
      try {
        await testCase.run();
        item.dataset.result = "pass";
        item.textContent = `PASS: ${testCase.name}`;
        passed += 1;
      } catch (error) {
        item.dataset.result = "fail";
        item.textContent = `FAIL: ${testCase.name} - ${error.message}`;
      }
      results.append(item);
    }

    summary.textContent = `${passed} of ${cases.length} tests passed.`;
    runButton.disabled = false;
    return passed === cases.length;
  }

  window.testRunner = { assert, register, runAll, withApp, withBlockedStorageApp };
  runButton.addEventListener("click", runAll);
})();

window.testRunner.register("initial load shows exactly one built-in quote", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quotes = doc.querySelectorAll(".quote-block .quote-text");
    assert(quotes.length === 1, "Expected exactly one quote text element.");
    assert(quotes[0].textContent.trim().length > 0, "Expected quote text on initial load.");
    assert(quotes[0].dataset.quoteId, "Expected the displayed quote to identify a built-in entry.");
  });
});

window.testRunner.register("author attribution is present only when non-empty", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quote = doc.getElementById("quote-text");
    const author = doc.getElementById("quote-author");
    assert(quote.textContent.trim().length > 0, "Expected attribution to belong to a displayed quote.");
    if (author.hidden) {
      assert(author.textContent.trim() === "", "An unattributed quote must not show empty attribution.");
    } else {
      assert(author.textContent.trim().length > 0, "A visible attribution must contain an author.");
    }
  });
});

window.testRunner.register("new quote selects a different built-in entry", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quote = doc.getElementById("quote-text");
    const currentId = quote.dataset.quoteId;
    doc.getElementById("new-quote").click();
    assert(quote.dataset.quoteId && quote.dataset.quoteId !== currentId, "Expected a different quote after activation.");
  });
});

window.testRunner.register("quote and favorite actions make no network requests", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp(async (app, doc) => {
    const resourcesBefore = app.performance.getEntriesByType("resource").length;
    doc.getElementById("new-quote").click();
    doc.getElementById("favorite-current").click();
    doc.querySelector("[data-remove-favorite]").click();
    await new Promise((resolve) => app.setTimeout(resolve, 50));
    const resourcesAfter = app.performance.getEntriesByType("resource").length;
    assert(resourcesAfter === resourcesBefore, "Expected quote and favorite actions to make no network requests.");
  });
});

window.testRunner.register("saving a favorite persists its ID across reload", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp(async (app, doc) => {
    const quoteId = doc.getElementById("quote-text").dataset.quoteId;
    doc.getElementById("favorite-current").click();
    const savedIds = JSON.parse(app.localStorage.getItem("quote-of-the-day:favorites:v1") || "[]");
    assert(savedIds.includes(quoteId), "Expected the current quote ID to be saved.");

    const frame = app.frameElement;
    const reloaded = new Promise((resolve, reject) => {
      frame.addEventListener("load", resolve, { once: true });
      frame.addEventListener("error", reject, { once: true });
    });
    app.location.reload();
    await reloaded;
    const savedAfterReload = JSON.parse(app.localStorage.getItem("quote-of-the-day:favorites:v1") || "[]");
    assert(savedAfterReload.includes(quoteId), "Expected the favorite to remain stored after reload.");
    assert(app.frameElement.contentDocument.querySelector(`[data-favorite-id="${quoteId}"]`), "Expected the saved favorite to render after reload.");
  });
});

window.testRunner.register("failed favorite save is not shown as successful", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    app.Storage.prototype.setItem = function () {
      throw new app.DOMException("Storage is unavailable.", "QuotaExceededError");
    };
    doc.getElementById("favorite-current").click();
    assert(doc.getElementById("favorite-current").getAttribute("aria-pressed") === "false", "Failed save must not mark the quote as saved.");
    assert(/not saved/i.test(doc.getElementById("status-message").textContent), "Expected an explicit save failure message.");
  });
});

window.testRunner.register("invalid stored favorites are reported as unavailable", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    assert(/unavailable/i.test(doc.getElementById("status-message").textContent), "Expected malformed favorite data to be reported.");
    assert(doc.getElementById("favorites-list").children.length === 0, "Invalid favorite data must not be shown as loaded.");
  }, "{invalid json");

  await withApp((app, doc) => {
    assert(/unavailable/i.test(doc.getElementById("status-message").textContent), "Expected unknown quote IDs to be reported.");
    assert(doc.getElementById("favorites-list").children.length === 0, "Unknown quote IDs must not be shown as loaded.");
  }, JSON.stringify(["unknown-quote-id"]));
});

window.testRunner.register("blocked storage is reported as unavailable", async () => {
  const { assert, withBlockedStorageApp } = window.testRunner;
  await withBlockedStorageApp((app, doc) => {
    assert(/unavailable/i.test(doc.getElementById("status-message").textContent), "Expected blocked storage to be reported.");
    assert(doc.getElementById("favorites-list").children.length === 0, "Blocked favorites must not appear loaded.");
  });
});

window.testRunner.register("empty favorites show a clear empty state", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    assert(!doc.getElementById("favorites-empty").hidden, "Expected the empty-state message to be visible.");
    assert(doc.getElementById("favorites-list").children.length === 0, "Expected no favorite entries.");
  });
});

window.testRunner.register("saved quote appears once in the favorites list", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quoteId = doc.getElementById("quote-text").dataset.quoteId;
    const quoteText = doc.getElementById("quote-text").textContent;
    doc.getElementById("favorite-current").click();
    const item = doc.querySelector(`[data-favorite-id="${quoteId}"]`);
    assert(item, "Expected the saved quote in the favorites list.");
    assert(item.textContent.includes(quoteText), "Expected the saved quote text in its list entry.");
    assert(doc.querySelectorAll(`[data-favorite-id="${quoteId}"]`).length === 1, "Expected one list entry for the quote.");
  });
});

window.testRunner.register("favorite storage keeps quote IDs unique", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    doc.getElementById("favorite-current").click();
    doc.getElementById("new-quote").click();
    doc.getElementById("favorite-current").click();
    const savedIds = JSON.parse(app.localStorage.getItem("quote-of-the-day:favorites:v1") || "[]");
    assert(savedIds.length === new Set(savedIds).size, "Expected favorite IDs to be unique.");
  });
});

window.testRunner.register("removing a favorite persists across reload", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp(async (app, doc) => {
    const quoteId = doc.getElementById("quote-text").dataset.quoteId;
    doc.getElementById("favorite-current").click();
    const removeButton = doc.querySelector(`[data-remove-favorite="${quoteId}"]`);
    assert(removeButton, "Expected a remove control for the saved quote.");
    removeButton.click();
    assert(!doc.querySelector(`[data-favorite-id="${quoteId}"]`), "Expected the removed quote to leave the list.");

    const frame = app.frameElement;
    const reloaded = new Promise((resolve, reject) => {
      frame.addEventListener("load", resolve, { once: true });
      frame.addEventListener("error", reject, { once: true });
    });
    app.location.reload();
    await reloaded;
    const savedIds = JSON.parse(app.localStorage.getItem("quote-of-the-day:favorites:v1") || "[]");
    assert(!savedIds.includes(quoteId), "Expected the removed ID to remain absent after reload.");
    assert(!frame.contentDocument.querySelector(`[data-favorite-id="${quoteId}"]`), "Expected the removed quote to stay out of the list after reload.");
  });
});

window.testRunner.register("100 loads show one quote and select multiple built-in entries", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp(async (app, initialDoc) => {
    const frame = app.frameElement;
    const seenIds = new Set();
    let doc = initialDoc;

    for (let load = 0; load < 100; load += 1) {
      const quotes = doc.querySelectorAll(".quote-block .quote-text");
      assert(quotes.length === 1, "Expected exactly one quote on every load.");
      assert(quotes[0].textContent.trim().length > 0, "Expected non-empty quote text on every load.");
      assert(quotes[0].dataset.quoteId, "Expected every quote to have a built-in ID.");
      seenIds.add(quotes[0].dataset.quoteId);

      if (load < 99) {
        const reloaded = new Promise((resolve, reject) => {
          frame.addEventListener("load", resolve, { once: true });
          frame.addEventListener("error", reject, { once: true });
        });
        frame.contentWindow.location.reload();
        await reloaded;
        doc = frame.contentDocument;
      }
    }

    assert(seenIds.size > 1, "Expected more than one distinct quote across 100 loads.");
  });
});

window.testRunner.register("new quote never repeats the current quote", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quote = doc.getElementById("quote-text");
    for (let selection = 0; selection < 100; selection += 1) {
      const previousId = quote.dataset.quoteId;
      doc.getElementById("new-quote").click();
      assert(quote.dataset.quoteId !== previousId, "New quote repeated the current entry.");
    }
  });
});

window.testRunner.register("failed favorite removal keeps saved state and reports failure", async () => {
  const { assert, withApp } = window.testRunner;
  await withApp((app, doc) => {
    const quoteId = doc.getElementById("quote-text").dataset.quoteId;
    doc.getElementById("favorite-current").click();
    const serializedBefore = app.localStorage.getItem("quote-of-the-day:favorites:v1");
    const removeButton = doc.querySelector(`[data-remove-favorite="${quoteId}"]`);
    assert(removeButton, "Expected a remove control for the saved quote.");

    app.Storage.prototype.setItem = function () {
      throw new app.DOMException("Storage is unavailable.", "QuotaExceededError");
    };
    removeButton.click();

    assert(doc.querySelector(`[data-favorite-id="${quoteId}"]`), "Failed removal must leave the quote in the list.");
    assert(doc.getElementById("favorite-current").getAttribute("aria-pressed") === "true", "Failed removal must keep the quote marked as saved.");
    assert(app.localStorage.getItem("quote-of-the-day:favorites:v1") === serializedBefore, "Failed removal must leave persisted favorites unchanged.");
    assert(/could not remove/i.test(doc.getElementById("status-message").textContent), "Expected a removal-specific failure message.");
  });
});
