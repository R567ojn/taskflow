# Runbook: rotating the database credential

Source of truth: Vault `secret/taskflow/db`. Postgres, the worker Secret and the API all follow it.

## Routine rotation (credential not believed compromised), measured 2026-12-31
1. `vault kv put secret/taskflow/db username=taskflow password=NEW` (a new version; the old one stays in history)
2. `ALTER USER taskflow WITH PASSWORD 'NEW'` in Postgres. From here the old password stops working for NEW connections; open connections stay valid.
3. `scripts/sync-db-secret.sh` rebuilds Secret db-credentials for the worker.
4. Roll the worker and the API (`kubectl rollout restart`). The API pods read the new value from Vault at start.
- Measured: 57 s end to end with load running, 0 non-200 of 270 requests. Order is "new first, switch consumers, old dies with the pods": nobody holds a credential that is about to stop working.

## Suspected compromise
The order changes, because the old credential must stop working immediately, not eventually:
1. Change the password in Postgres FIRST and terminate existing sessions of the old one (`SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='taskflow' AND pid <> pg_backend_pid()`).
2. Put the new password in Vault, sync the Secret, restart consumers straight away.
3. Accept a short outage of a few seconds to a minute: that is the price of cutting an attacker off. Announce it.
4. Afterwards: review database logs for the exposure window, and check how the secret leaked (the real fix).
The two procedures differ in ordering: routine rotation never breaks a working consumer; compromise rotation deliberately does, in exchange for speed.

## Dual-credential rotation (zero impact, not implemented here)
Create a second database user, move consumers to it, then drop the first. Vault's database secrets engine automates exactly this with short-lived credentials.
