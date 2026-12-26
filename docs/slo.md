# Service level objectives for the TaskFlow API

Measured during the Session 11 load test: availability SLI 1, p50 0.25635325479769977 s, p99 4.560194094156724 s, throughput 20.940637553440947 req/s.

## SLI 1: Availability of the tasks API
| Field | Value |
|---|---|
| SLI name | Availability of the tasks API |
| Specification | Proportion of HTTP requests to the API returning a non-5xx status |
| Implementation | `1 - sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))` |
| SLO | 99.9% over a rolling 30 days |
| Error budget | 0.1% of 30 days = 43.2 minutes of full unavailability per 30 days |
| Policy when exhausted | Feature work pauses; reliability work takes priority until the window rolls forward |
| Owner | Platform team |

## SLI 2: Latency of the tasks API
| Field | Value |
|---|---|
| SLI name | Latency of the tasks API |
| Specification | Proportion of requests completed in under 500 ms |
| Implementation | `sum(rate(http_request_duration_seconds_bucket{le="0.5"}[5m])) / sum(rate(http_request_duration_seconds_count[5m]))` |
| SLO | 99% over a rolling 30 days |
| Error budget | 1% of requests, equal to 7.2 hours of fully slow traffic per 30 days |
| Policy when exhausted | Performance work (queries, caching, capacity) before any new feature work |
| Owner | Platform team |

## Why percentiles and not averages
An average of 200 ms is consistent with half the users at 20 ms and half at 380 ms. The percentile shows the slow population.

## Dashboard
deploy/dashboards/taskflow-slo.json (throughput, error ratio, p50/p95/p99, error budget remaining), loaded into Grafana from a ConfigMap.
