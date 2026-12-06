# v5 versus v17 — source audit

Both versions are standalone HTML prototypes with dashboards, monitoring, patient detail, medication, meal, sleep, social activity, charts and report-related functions.

| Area | v5 | v17 source additions |
|---|---|---|
| Welcome flow | Existing notice/login flow | openWelcomeModal, closeWelcomeModal, onWmOverlayClick |
| Filters | filterPatients, clearSearch | setPatientFilter, _syncFilterButtons, _applyFilter |
| Session UI | Login functions | doLogout |
| Team introduction | No corresponding named functions | renderTeamPhotoGrid, saveTeamIntro |
| Photo management | No corresponding named functions | Group/member upload and deletion handlers |

Both files contain references to localStorage; persistence behavior requires runtime verification. The table is based on static JavaScript function inspection; the function differences were later confirmed at runtime in a browser (see [browser-test-report.md](browser-test-report.md)). No claims of clinical validity or measured usability improvement are made.

## Runtime verification (added)
Chrome tests confirm the five v17-only functions are absent in v5 and present in v17; both embed 57 patient records, while the UI hard-codes "48" and the PRD describes 14 illustrative records.

## v18 (added)
v18 keeps every v17 function and adds `esc()` and `countStats()`; see [v17-v18-changes.md](v17-v18-changes.md).
