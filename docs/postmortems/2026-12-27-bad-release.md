# Post-mortem: bad release returning 500 on /tasks (2026-12-27)

Status: drill (automated game day). Blameless format: the question is what let the failure reach users, not who deployed it.

## Summary
A release containing a defect that returned HTTP 500 for every /tasks request was deployed. The multi-window burn rate alert fired after 368s and the rollout was undone before diagnosis. Service was restored 730s after the bad deploy.

## Impact
- Duration: 730s from deploy to restored service.
- Requests affected: 13924.94679089027 server errors out of 18151.65490254249 in the incident window (fraction 0.7671).
- Error budget consumed: about 9.3 minutes of the 43.2 minutes available per 30 days (99.9% availability SLO).

## Timeline
| Time | Event |
|---|---|
| 06:35:23 | taskflow:1.3.0-bad deployed with kubectl set image |
| 06:41:31 | ErrorBudgetBurnFast fired (page) |
| 06:41:35 | Runbook slo-burn.md followed: mitigation first, kubectl rollout undo |
| 06:47:33 | /tasks answering 200 again, service restored |

False leads: none in the scripted run, since the responder follows the runbook. In a real incident, list every hypothesis that turned out to be wrong, with times.

## Contributing factors
1. The release reached all pods without a gate that exercises /tasks: the readiness probe only checks /readyz, which stayed healthy, so Kubernetes completed the rollout of a broken version.
2. There was no automated post-deploy verification (smoke test or canary) comparing error rates before promoting the release.
3. Detection depended on the burn-rate alert, which by design needs several minutes of data in both windows (MTTD 368s).
4. Nothing in review or CI hit the failing code path with a request.

## What went well
- The page fired on user-visible symptoms, not on a CPU graph.
- The runbook pointed to the fastest safe mitigation (rollout undo) and it worked in one command.
- maxUnavailable=0 limited blast radius during the rollout; previous revisions were kept, so rollback was instant.

## Action items
| # | Action (a system change) | Owner | Due | Status |
|---|---|---|---|---|
| 1 | Add scripts/predeploy_check.py to review: rejects manifests whose DATABASE_URL host is not a Service, or whose API memory limit is below 128Mi (covers the config-error and memory scenarios) | Platform team | 2027-01-03 | Done, with unit tests and a demonstration in this session |
| 2 | Add a post-deploy smoke test to the pipeline that requests /tasks and fails the release when it does not return 200 | Platform team | 2027-01-10 | Open |
| 3 | Make the readiness probe exercise the request path (not only /readyz), or add progressive delivery with automatic rollback on error rate (Session 15) | Platform team | 2027-01-26 | Open |
| 4 | Add an end-to-end test that calls every route once in CI | Platform team | 2027-01-10 | Open |
