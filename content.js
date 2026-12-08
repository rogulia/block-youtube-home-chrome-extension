const HIDE_STYLE_ID = "yhb-hide-home";
// Safety net: never leave the page hidden if storage never answers.
const HIDE_TIMEOUT_MS = 2000;

function hideHome() {
  const style = document.createElement("style");
  style.id = HIDE_STYLE_ID;
  style.textContent = "html{visibility:hidden!important}";
  document.documentElement.appendChild(style);
}

function showHome() {
  document.getElementById(HIDE_STYLE_ID)?.remove();
}

// hideWhileChecking is set only on a fresh page load: the home feed would
// otherwise flash while the async storage read is in flight.
function redirectIfHome(hideWhileChecking) {
  if (location.pathname !== "/") return;
  let hideTimer;
  if (hideWhileChecking) {
    hideHome();
    hideTimer = setTimeout(showHome, HIDE_TIMEOUT_MS);
  }
  chrome.storage.sync.get(
    { redirectUrl: DEFAULT_REDIRECT_URL },
    ({ redirectUrl }) => {
      chrome.storage.local.get(
        { pausedUntil: 0, redirectCount: 0 },
        (local) => {
          const isPaused = local.pausedUntil > Date.now();
          if (
            isPaused ||
            !redirectUrl ||
            location.pathname !== "/" ||
            redirectUrl === location.href
          ) {
            clearTimeout(hideTimer);
            showHome();
            return;
          }
          // Bump the counter first, then redirect, so the write isn't lost when
          // the page unloads. storage.local keeps this off the sync quota.
          chrome.storage.local.set(
            { redirectCount: local.redirectCount + 1 },
            () => {
              clearTimeout(hideTimer);
              location.replace(redirectUrl);
            },
          );
        },
      );
    },
  );
}

redirectIfHome(true);
window.addEventListener("yt-navigate-finish", () => redirectIfHome(false));
window.addEventListener("popstate", () => redirectIfHome(false));
