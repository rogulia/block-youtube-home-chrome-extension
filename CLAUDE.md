# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Communication

- Always respond to the user in Russian.

## Overview

"YouTube Home Blocker — Redirect & Focus" is a Manifest V3 Chrome extension that
redirects the YouTube homepage (`https://www.youtube.com/`) to a user-configurable
URL (default: Todoist Today). It exists to remove the YouTube home feed as a
distraction while leaving the rest of YouTube (search, video pages, etc.) usable.

There is no build step, package manager, test suite, or external dependencies —
the extension is plain JS/HTML loaded directly by Chrome.

## Development

- **Load locally:** `chrome://extensions` → enable Developer mode → "Load unpacked" → select this directory.
- **Apply changes:** after editing files, click the reload icon on the extension card in `chrome://extensions`. For `content.js` changes, also reload the YouTube tab.
- **Bump `version` in `manifest.json`** when packaging a new release.
- **Package for the store:** zip the file contents (not the parent folder) — `manifest.json`, `constants.js`, `content.js`, `popup.html`, `popup.js`, the `icons/` directory, and the `_locales/` directory. Omitting `_locales/` will break the localized name/description (and fail validation, since `manifest.json` uses `__MSG_…__` placeholders with `default_locale`).

## Landing site

`docs/` is the GitHub Pages site and is generated: every `docs/**/index.html`
and `docs/sitemap.xml` are written by `python3 site/build.py` (stdlib only)
from the template in `site/build.py`, landing strings in `site/i18n/<code>.json`
and SEO guide pages in `site/seo/<code>.json`. Never edit the generated HTML by
hand — change the source and rebuild. `docs/assets/` and `docs/robots.txt` are
maintained by hand. The site goes live on push to `main`.

## Icons

`manifest.json` references `icons/icon{16,32,48,128}.png` for both the toolbar
action and the store listing. All four PNGs must exist or the extension/store
upload will fail. 128×128 is the required store icon.

## Architecture

State is split across two storage areas:

- `chrome.storage.sync` (synced, user prefs): `redirectUrl`.
- `chrome.storage.local` (device-local): `redirectCount` — kept off the sync
  write quota because it updates on every redirect — and `pausedUntil` (epoch
  ms; redirecting is paused while it is in the future, `0` = active).

The moving parts:

- `content.js` — content script injected into all youtube.com pages at
  `document_start`. It reads `redirectUrl`/`pausedUntil` and, **only when the path is
  exactly `/`** and not paused, increments `redirectCount` in
  `storage.local` and then calls `location.replace()`. The counter write is
  nested in the `storage.local.set` callback so it completes before the page
  unloads. The early `run_at` and the exact-path guard are deliberate: they
  redirect the home feed before it renders without breaking any other YouTube
  page. It also re-runs the check on YouTube's `yt-navigate-finish` and
  `popstate` events so in-app navigation to `/` (e.g. clicking the logo) is
  caught, and skips the redirect when the target equals the current URL to
  avoid loops. On a fresh load it hides `<html>` via an injected style until
  the storage check finishes (removed when no redirect is needed, plus a 2 s
  timeout as a safety net) so the home feed never flashes.
- `popup.html` / `popup.js` — the toolbar popup UI. Loads the current
  `redirectUrl` into the input and writes it back to `chrome.storage.sync` on
  Save. The input is validated/normalized (schemeless entries get `https://`;
  only http(s) is accepted) and Save stays disabled until the value is valid.
  Pause chips (15m, 30m, 1h, 4h; labels via `Intl.NumberFormat`) write
  `pausedUntil` to `storage.local`; while paused the popup shows the resume
  time and a Resume button, and dims the form. A stat line renders
  `redirectCount`. Both stay live via a `chrome.storage.onChanged` listener.

The default redirect URL (`https://app.todoist.com/app/today`) lives in
`constants.js` as `DEFAULT_REDIRECT_URL`, shared by both `content.js` and
`popup.js`. Change it there.
