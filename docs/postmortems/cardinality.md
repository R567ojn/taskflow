# Post-mortem: metric cardinality explosion (drill, 2026-12-26)

## Summary
A change labelled http_requests_total with the raw URL path instead of the route template. Every distinct identifier created a new time series. This was reproduced deliberately with 4000 requests to unique paths.

## Impact (measured)
| | Before | During | After the fix is rolled out |
|---|---|---|---|
| Series in Prometheus head (prometheus_tsdb_head_series) | 53757 | 125634 | 129142 (stale series leave the head only after compaction, up to about 2 hours) |
| Prometheus memory (MiB) | 289 | 324 | |
| Distinct route label values | n/a | 4003 | |

On a real service with millions of identifiers this grows without limit until Prometheus runs out of memory and monitoring itself goes down, during the incident when it is needed most.

## Detection
- prometheus_tsdb_head_series rising steeply after a deploy.
- topk(10, count by (__name__) ({__name__=~".+"})) shows which metric owns the new series; count by (route) (http_requests_total) shows the label.

## Root cause
An identifier (user, task or request id) was used as a metric label. Identifiers belong in traces and logs; metric labels must have a small, bounded set of values.

## Fix
Removed the raw-path label (set RAW_PATH_LABELS back to off). The code uses the route template (/tasks/{task_id}/complete), which has a fixed number of values.

## Guardrails to add
1. A scrape limit on the ServiceMonitor (sampleLimit, labelLimit) so a runaway target is dropped instead of taking Prometheus down.
2. An alert on prometheus_tsdb_head_series growth rate and on the per-target series count (scrape_samples_scraped).
3. A code review checklist item: metric labels must be bounded; a unit test asserting that an unknown path produces the label 'unmatched'.
