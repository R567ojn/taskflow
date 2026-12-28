# ADR 0004: Zero-downtime rollouts and expand/contract migrations

## Status
Accepted.

## Context
Deployments were assumed to be zero-downtime but had never been measured. Schema changes are the part of a release that cannot be rolled back by redeploying.

## Decision
1. A rollout counts as zero-downtime only when the probe (scripts/probe.sh, 10 requests per second through the ingress) logs no non-200 response during it. Evidence is saved in docs/evidence/.
2. The Deployment keeps maxUnavailable 0, maxSurge 1, a readiness probe independent of liveness, preStop sleep 5 and a 30 s grace period.
3. Schema changes follow expand, migrate, contract across separate releases. The contract migration runs only after every running pod uses the new version.
4. Migrations set lock_timeout so a blocked ALTER fails fast instead of queuing behind long transactions and blocking every query.

## Consequences
Renaming a column takes three releases instead of one. In exchange, every step can be rolled back until the contract step, and the contract step has a verified precondition (no NULL in the new column, only the new version running).
