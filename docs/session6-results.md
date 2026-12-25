# Session 6 results (2026-12-15)

~~~
FAIL  metrics-server not serving metrics
PASS  RBAC least privilege (yes / no / no)
PASS  PodDisruptionBudget minAvailable=2 exists
PASS  ResourceQuota and LimitRange active (pods used: 8)
FAIL  HPA shows <unknown> targets
PASS  autoscaler scaled up under load (3 -> 12 replicas)
PASS  drain completed and never fewer than 2 API pods ready (min 6)
FAIL  allowed pod could not reach the database (policy too strict, or pod failed)
PASS  attacker blocked by NetworkPolicy (connection timeout)
PASS  application still healthy after policies
PASS  RBAC audit written (docs/rbac-audit.txt)
~~~

## Deviations from the manual
- The manual's expected 'kubectl auth can-i get configmaps' answer of yes is wrong when the Role uses resourceNames: a request without a name does not match. We test configmap/taskflow-config (yes) and another configmap (no).
- The manual's default-deny policy also blocks the API and Redis, so allow policies were added for Redis (from the app and worker) and for the API on port 8000.
- The node names are taskflow-worker and taskflow-worker2, not kind-taskflow-worker. The drained node was chosen so the database (a local volume pinned to one node) was not evicted.

Why the autoscaler scales up fast and down slowly: scaling up late costs user-visible latency, while scaling down early causes flapping and cold starts.
