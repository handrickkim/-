# Browser test report (v5 / v17)

**Status: newly added, executed and verified** (not part of the original submission). Source HTML files were not modified.

## Environment
- Python `unittest` + Playwright (Python), system Chrome (headless), desktop and mobile viewports.
- Files served from a local `http.server` bound to 127.0.0.1 (random port). No external services are required; font/CDN requests are ignored as network-only errors.
- Run: `python3 -m unittest tests/e2e_browser.py -v`

## Result
`Ran 21 tests — OK (expected failures = 4)` — the 4 expected failures are known defects documented below, kept as `expectedFailure` so they flip to "unexpected success" once fixed.

| Test class | Scope |
|---|---|
| LoginAndPermissions | Login gate and role-based UI |
| V17Flows | Dashboard, list/filter, detail, notices, report, settings |
| V17Mobile / V5Mobile | Mobile layout |
| V5Smoke | v5 loads and renders without page errors |
| VersionDifferences | Function-level v5 vs v17 comparison at runtime |

## Runtime-confirmed version difference
`openWelcomeModal`, `setPatientFilter`, `doLogout`, `renderTeamPhotoGrid`, `saveTeamIntro` exist in v17 and are absent in v5. Both embed 57 patient records.

## Findings (documented, not fixed — files left unchanged)
1. **Unescaped user text** — memo/notice text is inserted via `innerHTML` in v5 and v17 (stored-XSS pattern if ever backed by a server).
2. **Hard-coded totals** — the UI shows "48" older adults while the embedded data has 57 records; the PRD describes 14 illustrative records.
3. **Mobile admin list empty** — the card list is not rendered for the admin role on mobile (v5 and v17). Screenshots: `assets/screenshots/*mobile_admin_list_empty.png`.
4. **Client-side-only authentication/PIN** — the demo gate is for presentation only and provides no security.

## Limitations
- Chrome only; no cross-browser, accessibility-audit or performance testing.
- Data are illustrative demo data; no clinical validity or usability improvement is measured.

## Screenshots
`assets/screenshots/` — v17: login, dashboard, patient list, patient detail, notices, report; v5: dashboard. Demo names and placeholder phone numbers only.

## Update: v18
The four findings above were fixed in `arnd_v18.html` (v5/v17 untouched); see [v17-v18-changes.md](v17-v18-changes.md). The suite now has 43 tests (OK, expected failures = 4 — the same defects, still asserted against v5/v17). Finding 4 is addressed by labelling only: the gate remains client-side.
