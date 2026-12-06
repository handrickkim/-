# v5 versus v17 — source audit

Both versions are standalone HTML prototypes with dashboards, monitoring, patient detail, medication, meal, sleep, social activity, charts and report-related functions.

| Area | v5 | v17 source additions |
|---|---|---|
| Welcome flow | Existing notice/login flow | openWelcomeModal, closeWelcomeModal, onWmOverlayClick |
| Filters | filterPatients, clearSearch | setPatientFilter, _syncFilterButtons, _applyFilter |
| Session UI | Login functions | doLogout |
| Team introduction | No corresponding named functions | renderTeamPhotoGrid, saveTeamIntro |
| Photo management | No corresponding named functions | Group/member upload and deletion handlers |

Both files contain references to localStorage; persistence behavior requires runtime verification. This comparison is based on static JavaScript function inspection, not browser testing. No claims of clinical validity or measured usability improvement are made.
