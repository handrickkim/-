# v17 → v18 changes

`arnd_v5.html` and `arnd_v17.html` are preserved byte-for-byte. `arnd_v18.html` is a **new, post-submission** revision (not part of the competition entries) that fixes the defects found by the browser tests in [browser-test-report.md](browser-test-report.md). All data remain fictional demo data.

| # | v17 behaviour | v18 change | Verified by (tests/e2e_browser.py) |
|---|---|---|---|
| 1 | Memo, notice, timeline and report text inserted with `innerHTML` (HTML/script injection) | New `esc()` helper applied at every render site of user-entered text: notice title/author/date/targets, memo text/author/date, timeline text/author, report body, medication-rejection note | `V18Flows.test_user_text_is_escaped`, `test_xss_payload_in_notice_detail_memo_and_timeline_is_inert`, `test_esc_helper` — the payload `<img onerror>` stays inert and is displayed as literal text |
| 2 | Hard-coded head counts ("48", "43명", completion rate 89.6%) | `countStats()` derives total / normal / attention / rate from the embedded `PATIENTS` array: dashboard total, list heading, KPI cards, report summary, weekly-report text, text export | `test_displayed_totals_match_record_count`, `test_counts_are_derived_from_embedded_data` (a record added at runtime changes every figure) |
| 3 | Admin on a narrow screen saw an empty patient list | `navigate('p2')` now also calls `renderMobileCards()` | `V18Mobile.test_mobile_list_shows_cards_for_admin_role`, `test_mobile_cards_respect_search_after_navigation` |
| 4 | Demo gate looked like real authentication | Login screen and PIN overlay state that the gate is a demo-only, browser-side lock and not real security; do not enter real personal data | `test_demo_auth_is_labelled_as_not_real_security` |

## Not changed (kept as in v17)
- The demo password/PIN mechanism itself (still client-side; it provides no security). Production use would need server-side authentication.
- Static sample figures that are not head counts (e.g. weekly sample statistics, monthly report text) and the fall/medication rates.
- Patient names and other constant demo data are not escaped individually because they are not user input; user-entered text is.
- On narrow screens the patient cards render below the weather/UV cards of the list page (layout inherited from v17).
- Only Chrome was tested; no accessibility or cross-browser audit.

## Result
`python3 -B -I tests/e2e_browser.py` → **Ran 43 tests, OK (expected failures = 4)**. The 4 expected failures are the original defects, still asserted against v5/v17 (v17: totals, escaping, mobile list; v5: mobile list) to show they are real and fixed only in v18. Screenshots: `assets/screenshots/arnd_v18_*.png`.
