# Runbook: SLO burn rate high

## Impact
Users are receiving 5xx responses from the tasks API, or the API is restarting.

## First checks (in order, 60 seconds each)
1. `kubectl get pods -l app=taskflow` - are pods running and ready? Restarts climbing?
2. `kubectl get endpoints taskflow` - are there endpoints?
3. Grafana "TaskFlow SLO" dashboard - which route and which status code?
4. `kubectl rollout history deployment/taskflow` - did something deploy in the last hour?

## Mitigations (prefer the fastest safe one)
- Recent deployment: `kubectl rollout undo deployment/taskflow`, then diagnose afterwards.
- Database unavailable: `kubectl get pods -l app=postgres`; see db-down.md.
- Pods restarting with exit code 137: `kubectl describe pod <pod>` shows OOMKilled; undo the change that lowered the memory limit.
- Load-related: `kubectl scale deployment/taskflow --replicas=<n>`.

## Escalation
If not mitigated within 15 minutes, escalate to the engineering lead.

## Do not
Do not restart pods before capturing `kubectl logs --previous`; you will destroy the evidence.
