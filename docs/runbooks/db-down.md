# Runbook: database unavailable

## Impact
No API pod is ready, because readiness depends on the database. Pods stay running (liveness does not depend on it), so there is no restart storm, but users get connection errors.

## First checks
1. `kubectl get pods -l app=postgres` - is the pod there and Ready?
2. `kubectl get statefulset postgres` - was it scaled to 0?
3. `kubectl describe pod postgres-0` - events: scheduling, volume, image.

## Mitigation
- Scaled down by mistake: `kubectl scale statefulset/postgres --replicas=1`, then watch `kubectl get endpoints taskflow` fill again.
- Pod crashing: `kubectl logs postgres-0 --previous`, fix the cause, do not delete the volume claim.

## Do not
Do not restart the API pods: they are healthy, and restarting them does not help while the database is down.
