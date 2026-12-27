# Post-mortem: bad release returning 500 on /tasks (2026-12-26)

Status: drill (automated game day). Blameless format: the question is what let the failure reach users, not who deployed it.

## Summary
A release containing a defect that returned HTTP 500 for every /tasks request was deployed. The multi-window burn rate alert fired after n/as and the rollout was undone before diagnosis. Service was restored 576s after the bad deploy.

## Impact
- Duration: 576s from deploy to restored service.
- Requests affected: 0 server errors out of 4419.88932005359 in the incident window (fraction 0.0000).
- Error budget consumed: about 0.0 minutes of the 43.2 minutes available per 30 days (99.9% availability SLO).

## Timeline
| Time | Event |
|---|---|
| 05:21:22 | taskflow:1.3.0-bad deployed with kubectl set image |
| 05:30:24 | Runbook slo-burn.md followed: mitigation first, kubectl rollout undo |
| 05:30:58 | /tasks answering 200 again, service restored |

False leads: none in the scripted run, since the responder follows the runbook. In a real incident, list every hypothesis that turned out to be wrong, with times.

## Contributing factors
1. The release reached all pods without a gate that exercises /tasks: the readiness probe only checks /readyz, which stayed healthy, so Kubernetes completed the rollout of a broken version.
2. There was no automated post-deploy verification (smoke test or canary) comparing error rates before promoting the release.
3. Detection depended on the burn-rate alert, which by design needs several minutes of data in both windows (MTTD n/as).
4. Nothing in review or CI hit the failing code path with a request.

## What went well
- The page fired on user-visible symptoms, not on a CPU graph.
- The runbook pointed to the fastest safe mitigation (rollout undo) and it worked in one command.
- maxUnavailable=0 limited blast radius during the rollout; previous revisions were kept, so rollback was instant.

## Action items
| # | Action (a system change) | Owner | Due | Status |
|---|---|---|---|---|
| 1 | Add scripts/predeploy_check.py to review: rejects manifests whose DATABASE_URL host is not a Service, or whose API memory limit is below 128Mi (covers the config-error and memory scenarios) | Platform team | 2027-01-02 | Done, with unit tests and a demonstration in this session |
| 2 | Add a post-deploy smoke test to the pipeline that requests /tasks and fails the release when it does not return 200 | Platform team | 2027-01-09 | Open |
| 3 | Make the readiness probe exercise the request path (not only /readyz), or add progressive delivery with automatic rollback on error rate (Session 15) | Platform team | 2027-01-25 | Open |
| 4 | Add an end-to-end test that calls every route once in CI | Platform team | 2027-01-09 | Open |
