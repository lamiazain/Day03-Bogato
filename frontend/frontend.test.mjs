// Frontend tests — the presentation-tier counterpart of backend/test_app.py.
//
// Runs with Node's built-in test runner (no framework): `npm test`.
// jsdom gives us a fake browser DOM; `fetch` is mocked, so no backend or
// network is needed. We load the REAL src/main.js into the fake DOM and check
// that it behaves: shows the count on load, increments on click, handles
// errors.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import pkg from "jsdom";

const { JSDOM } = pkg;
const MAIN_JS = readFileSync(new URL("./src/main.js", import.meta.url), "utf8");

// --- helpers ---------------------------------------------------------------

// A fake fetch. `handler(url, opts)` decides the response; calls are recorded.
function mockFetch(handler) {
  const calls = [];
  const fn = async (url, opts = {}) => {
    calls.push({ url, method: opts.method || "GET" });
    return handler(url, opts);
  };
  fn.calls = calls;
  return fn;
}
const jsonOk = (body) => ({ ok: true, status: 200, json: async () => body });

// Mount main.js into a fresh jsdom document wired to our mock fetch.
function mountApp(fetchFn) {
  const dom = new JSDOM(
    `<!DOCTYPE html><body>
       <span id="count">—</span>
       <button id="visit">Record a visit</button>
       <p id="status"></p>
     </body>`,
    { runScripts: "dangerously", url: "http://localhost:8080/" }
  );
  dom.window.fetch = fetchFn; // inject the mock BEFORE the app runs
  const script = dom.window.document.createElement("script");
  script.textContent = MAIN_JS; // executes synchronously (loadCount fires)
  dom.window.document.body.appendChild(script);
  return dom.window.document;
}

// Let pending fetch promises (loadCount / recordVisit) resolve.
const flush = () => new Promise((r) => setTimeout(r, 0));

// --- tests -----------------------------------------------------------------

test("loads and displays the count on startup (GET /api/visits)", async () => {
  const fetchFn = mockFetch(() => jsonOk({ count: 5 }));
  const doc = mountApp(fetchFn);
  await flush();

  assert.equal(doc.getElementById("count").textContent, "5");
  assert.ok(fetchFn.calls.some((c) => c.url === "/api/visits" && c.method === "GET"));
});

test("clicking the button records a visit (POST) and updates the count", async () => {
  const fetchFn = mockFetch((_url, opts) =>
    (opts.method || "GET") === "POST" ? jsonOk({ count: 6 }) : jsonOk({ count: 5 })
  );
  const doc = mountApp(fetchFn);
  await flush(); // initial load -> 5

  doc.getElementById("visit").click();
  await flush(); // POST resolves -> 6

  assert.equal(doc.getElementById("count").textContent, "6");
  assert.match(doc.getElementById("status").textContent, /recorded/i);
  assert.equal(doc.getElementById("visit").disabled, false); // re-enabled
});

test("shows a friendly status when the backend is unreachable", async () => {
  const fetchFn = mockFetch(() => {
    throw new Error("network down");
  });
  const doc = mountApp(fetchFn);
  await flush();

  assert.match(doc.getElementById("status").textContent, /unreachable/i);
  assert.equal(doc.getElementById("count").textContent, "—"); // unchanged
});
