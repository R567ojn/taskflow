# Session 5 results (2026-12-15)

~~~
PASS  images taskflow:1.0.0 and 1.1.0 built
FAIL  nodes (1 ready)
FAIL  endpoints (0)
FAIL  healthz version ()
PASS  rolled forward to 1.1.0 and back to 1.0.0
PASS  wrong liveness probe caused a restart storm (6 restarts)
PASS  correct probe: pods stayed up (0 restarts), endpoints withdrawn
PASS  deleted pods were replaced automatically (6 running)
PASS  reproduced ImagePullBackOff
PASS  reproduced CrashLoopBackOff
PASS  reproduced OOMKilled
PASS  reproduced Pending (unschedulable)
PASS  reproduced Service with no endpoints
~~~

## Probe experiment
Restarts with liveness on /readyz while the database was down: 6. Restarts with liveness on /healthz and the same fault: 0, with ready endpoints = 0.

With the wrong probe, a database outage made every pod fail its liveness check, so Kubernetes kept killing healthy processes and none could recover until the database returned; if it had come back after five minutes, the pods would still have been mid restart loop with growing back-off delays, turning a dependency outage into a longer application outage. With the correct probe, /healthz only reports that the process itself is alive, so pods stay up and merely drop out of the Service (readiness fails) until the database returns, which is the right behaviour because restarting the app cannot fix a missing database.
