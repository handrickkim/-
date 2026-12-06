# AULD — Administrator Dashboard PRD Summary

Public portfolio summary of the hackathon PRD, not a claim that all proposed features are implemented in every version.

## Target users and problem
Social workers, day-care center managers and home-care institution staff need a fast way to prioritize older adults whose daily signals have changed. Fragmented manual notes make comparisons difficult.

## MVP requirements
1. Home dashboard: counts for monitored older adults, risk categories and cases requiring attention; top four priority cases.
2. Monitoring list: search by name or area, filter by risk level, sort by score/name/contact recency; show signal badges and seven-day activity trends.
3. Individual detail: risk reasons, meal confirmation, contact response, sleep, outing changes, activity trends and caregiver-contact/visit-note workflows.

Additional requirements: institutional reports, configurable risk thresholds and notification settings.

## Data and risk presentation
The PRD specifies 14 illustrative older-adult records and heuristic scoring based on activity decline, unanswered contact, missing meal confirmation, sleep changes and reduced outings. The score is a prioritization demonstration, not a validated medical risk model.

## Design and implementation
Responsive browser-based HTML/CSS/JavaScript, card-based chartboard concept, color and textual risk labels, progressive disclosure of detail. AI tools listed in the PRD include Claude and ChatGPT. The documented MVP did not require a backend or persistent storage.

## Demonstration workflow
Dashboard → priority case → detail and risk explanation → contact or visit-record workflow → monitoring list → institutional report → settings.

## Proposed extensions
Wearable/public-data integration, caregiver application, reliable persistence, access control, privacy safeguards and field validation. These are future product requirements, not verified capabilities.

> Note (added after browser testing): the shipped HTML embeds 57 records and displays a hard-coded total of 48, which differs from the 14 records described above. See [browser-test-report.md](browser-test-report.md).
