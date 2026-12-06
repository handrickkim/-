# Public data and AI design (proposed methodology)

This is a follow-up design document, not evidence of completed sensor integration or trained clinical models.

## Pipeline
1. Collect consented wearable daily summaries (activity, sleep and meal indicators) and public environmental measurements (temperature, daily temperature range, PM2.5/PM10 and, where available, noise). Record units, timestamps, geographic resolution and missingness.
2. Align by local date and coarse area; avoid sharing exact residence coordinates. Never interpret a missing wearable observation as a confirmed adverse event.
3. Estimate individual baselines using previous valid days only; calculate changes in activity, sleep and contact patterns. Preserve missingness indicators and flag insufficient history.
4. Use transparent rule-based priorities first. Combine daily changes and environmental context as possible explanations, not causal conclusions. Escalation and coaching suggestions require human review.
5. If consented labeled longitudinal data become available, compare a simple logistic baseline and tree-based model using person-disjoint and time-forward validation. Fit preprocessing on training data only. Evaluate precision, recall, PR-AUC, calibration, false alerts per person-day and performance across relevant groups.
6. Review false negatives and false alerts with care professionals. Establish thresholds based on operational capacity and safety. Do not deploy until prospective validation and privacy/security review are completed.

## Current boundary
The HTML dashboard is a demonstration interface. Public-data feeds, wearable integrations, model training and prospective clinical evaluation are proposed work. Environmental exposure is not an individual diagnosis. Emergency response must not depend on an unvalidated score.
