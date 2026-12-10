# AULD (아울드) — Data-Driven Elder Care

**Student startup club project | Soonchunhyang University | 2026**

AULD is a team initiative to detect changes in older adults' daily living patterns and support personalized care through wearable signals, public environmental data, and an institution-facing dashboard.

## What this repository contains

| Layer | Status |
|---|---|
| Wearable sensing, public-data risk model, institution-facing service | Proposed concept only. This repository contains no sensor integration, trained model or backend |
| Administrator dashboard prototype (`arnd_v5.html`, `arnd_v17.html`, `arnd_v18.html`) | Static single-file HTML/JavaScript prototypes. They make no backend requests (no `fetch` or `XMLHttpRequest` calls) |
| Data in the prototypes | Fictional demo records, as stated in `tests/e2e_browser.py`; the demo login gate is client-side only |
| Risk scores | Heuristic scores over illustrative records; not validated predictions |
| Tests | Browser tests in `tests/e2e_browser.py`, run in CI |

## Problem and product vision

Care staff and family members may struggle to recognize changes in meals, sleep, activity, medication, and social contact when records are fragmented. The proposed platform connects three groups:

- Older adults: accessible guidance through large text, voice and vibration.
- Family caregivers: change alerts, possible contextual explanations and suggested follow-up.
- Care institutions: risk-prioritized monitoring, reports and visit planning.

The team's proposed architecture combines watch sensors with weather, fine particulate matter and other public environmental data. Contextual analysis is intended to suggest possible causes of changes and appropriate actions, not establish medical diagnoses.

## My role — Jaehyun Kim

AI & Big Data undergraduate; software, data analysis and product requirements documentation.

- Participated in public-data-based sleep and living-environment risk analysis and AI system design, including consideration of temperature, air quality and noise.
- Worked on the software and data-analysis component of the startup proposal, including daily-pattern analysis and the planned risk-classification workflow.
- Contributed to defining the administrator dashboard's PRD: target users, problem definition, MVP scope, user flows, functional requirements, risk presentation and demonstration scenarios.
- Participated in AI-assisted web prototyping for care-management workflows. The repository preserves the v5 and v17 HTML prototypes and the v18 post-submission revision.

The hardware, wearable sensing algorithms, team interviews and business strategy are team activities; they are not attributed to me individually.

## Startup activity and milestones

| Period | Activity | Outcome / scope |
|---|---|---|
| 2026, first half | Student startup club ideation and business planning | Proposed public-data-based daily change detection and personalized elder-care coaching |
| 2026-05-15 | Soonchunhyang University Startup Club Idea League, START-UP Track 2 | Bronze Award (team) |
| 2026 | Promising Student Startup Team 300+ business plan | Prepared a business proposal covering user needs, product architecture, MVP, commercialization and validation plans; selection status not claimed |
| 2026-06-17 | Local Startup Item Competition, Soonchunhyang University | Grand Prize (team); wearable/public-data care platform proposal |
| 2026-06-29 | AI vibe coding hackathon and dashboard PRD | AI Prompt Award (team); responsive care dashboard prototyping |
| Current repository | HTML prototype iterations | v5 and v17 archived; v18 is the latest post-submission revision |

Award dates are verified from the three supplied certificates. See [activity history](docs/activity-history.md) and [product requirements summary](docs/product-requirements.md).

## Customer discovery and business planning (team)

Competition materials and the business plan report interviews with 20 older adults, 21 family caregivers, and 32 local-government/care professionals (73 total). The team proposed starting with day-care and home-care institutions in Asan/Chungnam, then expanding to public care programs through a B2B2G model. Institution dashboard subscriptions, family premium features and wearable sales were considered. These are business plans, not verified sales or deployments.

## Prototype and source

- [v18 — latest post-submission revision](arnd_v18.html) ([changes](docs/v17-v18-changes.md))
- [v17 — archived prototype](arnd_v17.html)
- [v5 — archived prototype](arnd_v5.html)

Download the HTML file and open it in a modern browser. External fonts may require internet access. The prototypes are static files with fictional demo data.

The dashboard PRD describes risk summaries, top-priority cases, searchable/filterable monitoring, detailed activity trends, caregiver contact and visit-record workflows, institutional reports and risk-threshold settings. The documented MVP used 14 illustrative older-adult records and heuristic risk scores based on activity decline, unanswered contact, meal confirmation, sleep and outings. The PRD describes a front-end-only MVP; proposed integrations and clinical validation are not completed features.

**Verification (added):** the prototypes were run in headless Chrome — 43 tests were reported run: 39 normal passes and 4 expected failures retained for legacy versions. The AI-assisted v18 follow-up addresses unsafe user-input rendering, hard-coded totals and mobile list rendering; demo authentication is labelled, not secured. See [browser test report](docs/browser-test-report.md); run `python3 -m unittest tests/e2e_browser.py -v` (needs Playwright + Chrome).

![v18 dashboard](assets/screenshots/arnd_v18_dashboard.png)

[Mobile monitoring screenshot](assets/screenshots/arnd_v18_mobile_admin_list.png) · [All screenshots](assets/screenshots)

**Stack:** HTML, CSS, JavaScript; AI-assisted prototyping (Claude and ChatGPT); public-data and AI analysis planning.

## Awards

- Bronze Award — 2026 Soonchunhyang University Startup Club Idea League, START-UP Track 2.
- Grand Prize — 2026 Soonchunhyang University Local Startup Item Competition.
- AI Prompt Award — AI vibe coding hackathon (2026-06-29; verified certificate).

The award certificates spell the name "Jae Hyun Kim"; see [verified award dates](docs/awards.md).

## Limitations and privacy

This is a student startup research and UI prototype, not a production medical service. No validated clinical prediction accuracy, live wearable integration, completed field trial, patent grant or revenue is claimed. The v17 demo contact numbers were replaced with placeholders before publication. Raw interview records, internal business documents and private information are not included.

## Further documentation
- [Verified award dates](docs/awards.md)
- [Public data and AI design — proposed methodology](docs/public-data-ai-design.md)
- [v5 vs v17 source comparison (static + runtime)](docs/version-comparison.md)
- [Browser test report and known issues](docs/browser-test-report.md)
- [v17 → v18 changes](docs/v17-v18-changes.md)
