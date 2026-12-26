# Session 11 results (2026-12-26)

~~~
PASS  ruff lint and format are clean
PASS  metrics unit test passes
PASS  the running app exposes /metrics (taskflow:1.2.0)
FAIL  Prometheus or Grafana not ready
PASS  Loki is ready
PASS  Prometheus scrapes TaskFlow: 3 targets UP
FAIL  dashboard not visible in Grafana
FAIL  Loki data source missing
PASS  PromQL answers: throughput 20.9 req/s, p99 latency 4.560194094156724 s
PASS  availability SLI measured: 1
FAIL  no logs in Loki
PASS  cardinality explosion reproduced: +71877 series from one bad label (distinct routes: 4003)
PASS  docs/slo.md written with two SLIs, objectives and error budgets
~~~

## Notes
- Metrics use route templates for labels. Cardinality drill: head series 53757 -> 125634.
- The ServiceMonitor scrapes /metrics/ (with the trailing slash) because the app mounts the metrics app at /metrics.
- Tracing code is in deploy/tracing/tracing.py with requirements-tracing.txt; it is opt-in and not deployed (TC 11.2 needs Tempo).
- Not done: Tempo and trace-to-log navigation (TC 11.2), RED and USE dashboards (TC 11.3), queue depth analysis (TC 11.4), observability cost estimate (TC 11.5).
- Port-forwards used: Prometheus 9090, Grafana 3000 (admin / labpassword), Loki 3100; they stop when this script ends.

## Fix applied after the first run
- WSL's default inotify limits were too low for Promtail and Grafana (error: too many open files). Raised with sysctl fs.inotify.max_user_instances=8192 and max_user_watches=1048576. After a WSL restart, run the same two sysctl commands again before starting the monitoring stack.
FAIL  Grafana still not ready
PASS  Promtail runs on all 3 nodes
FAIL  Loki data source
FAIL  dashboard not visible in Grafana
PASS  application logs are searchable in Loki
