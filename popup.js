const form = document.getElementById("form");
const input = document.getElementById("url");
const save = document.getElementById("save");
const hint = document.getElementById("hint");
const statusEl = document.getElementById("status");
const pauseRow = document.getElementById("pauseRow");
const chips = document.getElementById("chips");
const resume = document.getElementById("resume");
const stat = document.getElementById("stat");
const rate = document.getElementById("rate");
const rateLink = document.getElementById("rateLink");

const REVIEW_URL =
  "https://chromewebstore.google.com/detail/iicjmmpbljanedonobppjkndnhjdflgp/reviews";
// Ask for a store review only once the extension has clearly earned it.
const RATE_PROMPT_THRESHOLD = 15;

// Localize static markup via chrome.i18n. Elements carry data-i18n="<key>".
function applyI18n() {
  for (const el of document.querySelectorAll("[data-i18n]")) {
    const msg = chrome.i18n.getMessage(el.dataset.i18n);
    if (msg) el.textContent = msg;
  }
  const dir = chrome.i18n.getMessage("@@bidi_dir");
  if (dir) document.documentElement.dir = dir;
}
applyI18n();

// Standard host shapes: RFC-1123 domain with a real TLD, IPv4 literal, or localhost.
const DOMAIN_RE =
  /^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})$/i;
const IPV4_RE =
  /^(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)$/;

function isAcceptableHost(host) {
  return host === "localhost" || DOMAIN_RE.test(host) || IPV4_RE.test(host);
}

function normalizeUrl(value) {
  const trimmed = value.trim();
  if (!trimmed) return null;
  const withScheme = /^https?:\/\//i.test(trimmed)
    ? trimmed
    : `https://${trimmed}`;
  try {
    const url = new URL(withScheme);
    if (url.protocol !== "http:" && url.protocol !== "https:") return null;
    if (!isAcceptableHost(url.hostname)) return null;
    return url.href;
  } catch {
    return null;
  }
}

function refreshValidity() {
  const valid = normalizeUrl(input.value) !== null;
  save.disabled = !valid;
  hint.hidden = valid || input.value.trim() === "";
  return valid;
}

const PAUSE_OPTIONS_MIN = [15, 30, 60, 240];
const uiLang = chrome.i18n.getUILanguage();

function formatDuration(minutes) {
  const isWholeHours = minutes % 60 === 0;
  return new Intl.NumberFormat(uiLang, {
    style: "unit",
    unit: isWholeHours ? "hour" : "minute",
    unitDisplay: "narrow",
  }).format(isWholeHours ? minutes / 60 : minutes);
}

function renderPause(pausedUntil) {
  const isPaused = pausedUntil > Date.now();
  document.body.classList.toggle("paused", isPaused);
  pauseRow.hidden = isPaused;
  resume.hidden = !isPaused;
  statusEl.textContent = isPaused
    ? chrome.i18n.getMessage(
        "pausedUntil",
        new Date(pausedUntil).toLocaleTimeString(uiLang, { timeStyle: "short" }),
      )
    : chrome.i18n.getMessage("toggleOn");
}

for (const minutes of PAUSE_OPTIONS_MIN) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = formatDuration(minutes);
  button.addEventListener("click", () =>
    chrome.storage.local.set({ pausedUntil: Date.now() + minutes * 60000 }),
  );
  chips.append(button);
}

resume.addEventListener("click", () =>
  chrome.storage.local.set({ pausedUntil: 0 }),
);

function renderCount(count) {
  if (!count) {
    stat.textContent = chrome.i18n.getMessage("statZero");
    return;
  }
  // The bold count is passed as the substitution so each locale controls
  // where the number sits in the sentence.
  stat.innerHTML = chrome.i18n.getMessage("statCount", `<b>${count}</b>`);
}

chrome.storage.sync.get({ redirectUrl: DEFAULT_REDIRECT_URL }, (data) => {
  input.value = data.redirectUrl;
  refreshValidity();
});

chrome.storage.local.get({ redirectCount: 0, pausedUntil: 0 }, (data) => {
  renderPause(data.pausedUntil);
  renderCount(data.redirectCount);
  maybeShowRate(data.redirectCount);
});

// Keep the counter and pause state live while the popup is open.
chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.redirectCount) {
    renderCount(changes.redirectCount.newValue);
    maybeShowRate(changes.redirectCount.newValue);
  }
  if (changes.pausedUntil) renderPause(changes.pausedUntil.newValue);
});

function maybeShowRate(count) {
  if (count < RATE_PROMPT_THRESHOLD) return;
  chrome.storage.local.get({ ratePromptDone: false }, (data) => {
    if (!data.ratePromptDone) rate.hidden = false;
  });
}

function dismissRate() {
  rate.hidden = true;
  chrome.storage.local.set({ ratePromptDone: true });
}

rateLink.href = REVIEW_URL;
rateLink.addEventListener("click", dismissRate);

input.addEventListener("input", refreshValidity);

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const normalized = normalizeUrl(input.value);
  if (!normalized) {
    refreshValidity();
    return;
  }
  input.value = normalized;
  chrome.storage.sync.set({ redirectUrl: normalized }, () => {
    save.textContent = chrome.i18n.getMessage("btnSaved");
    save.classList.add("saved");
    setTimeout(() => {
      save.textContent = chrome.i18n.getMessage("btnSave");
      save.classList.remove("saved");
    }, 1500);
  });
});
