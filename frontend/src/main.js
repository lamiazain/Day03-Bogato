// Presentation tier. Talks to the backend through a relative /api path,
// which nginx proxies to the backend container (see nginx.conf). Because the
// path is relative, the browser never needs to know the backend's address.

const countEl = document.getElementById("count");
const statusEl = document.getElementById("status");
const button = document.getElementById("visit");

async function loadCount() {
  try {
    const res = await fetch("/api/visits");
    const data = await res.json();
    countEl.textContent = data.count;
    statusEl.textContent = "Loaded from the database.";
  } catch (err) {
    statusEl.textContent = "Backend unreachable — is the API running?";
  }
}

async function recordVisit() {
  button.disabled = true;
  try {
    const res = await fetch("/api/visits", { method: "POST" });
    const data = await res.json();
    countEl.textContent = data.count;
    statusEl.textContent = "Visit recorded!";
  } catch (err) {
    statusEl.textContent = "Could not record visit.";
  } finally {
    button.disabled = false;
  }
}

button.addEventListener("click", recordVisit);
loadCount();
