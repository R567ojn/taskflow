# Game day results (2026-12-27)

Automated drill. A script injects each fault, a poller records when the alert fires (MTTD) and when /tasks answers 200 again (MTTR), and the mitigation follows docs/runbooks/. The times measure the system's detection and recovery; they do not measure human reaction time. The roles (commander, operations, communications) are not exercised in an automated run; in a team drill the same table is filled in by the person acting as communications.

| # | Scenario | Injected | First alert | MTTD | Mitigated and restored | MTTR | Detected by |
|---|---|---|---|---|---|---|---|
| 1 | Dependency loss (postgres scaled to 0) | earlier run | - | 117s | - | 132s | TaskFlowNoReadyPods (the request-based SLI is blind here: no pod is ready, so no 5xx is ever counted) |
| 3 | Memory limit 48Mi (requests=limits) | earlier run | - | 144s | - | 166s | TaskFlowPodRestarting; cause OOMKilled 137 from kubectl describe. Users never affected: maxUnavailable=0 kept old pods serving |
| 2 | Bad release (500 on /tasks) | 06:35:23 | 06:41:31 | 368s | 06:47:33 | 730s | ErrorBudgetBurnFast (multi-window burn rate); mitigated by rollout undo before diagnosis |
| 5 | Config error (DATABASE_URL to a missing host) | n/a | n/a | n/a | n/a | n/a | Not injected live: the pre-deployment check rejects the manifest (see docs/postmortems). A live injection would only stall a rollout silently (old pods keep serving), which no request-based alert can see |
- Not run: scenarios 4, 6, 7 and 8.

## What this drill showed beyond the alerts firing
- A request-based error-rate alert is blind to a total outage: when no pod is ready, requests never reach the application, so there are no 5xx to count. The TaskFlowNoReadyPods alert exists for exactly that reason.
- Because readiness depends on the database and liveness does not, losing the database drained the endpoints without a restart storm.
- A failed rollout with maxUnavailable=0 is invisible to users but visible in restarts, so it needs its own alert.
