#!/usr/bin/env bash
# Builds Secret db-credentials (used by Postgres and the worker) FROM Vault, the source of truth.
# Nothing secret is stored in Git. The token below is the Vault DEV-mode root token: lab only.
set -euo pipefail
V() { kubectl -n vault exec vault-0 -- env VAULT_TOKEN="${VAULT_TOKEN:-root}" VAULT_ADDR=http://127.0.0.1:8200 vault "$@" </dev/null; }
user=$(V kv get -field=username secret/taskflow/db)
pw=$(V kv get -field=password secret/taskflow/db)
manifest=$(kubectl create secret generic db-credentials --from-literal=POSTGRES_USER="$user" \
  --from-literal=POSTGRES_PASSWORD="$pw" --from-literal=POSTGRES_DB=taskflow --dry-run=client -o yaml)
# replace (not apply): apply would copy the new password into the last-applied annotation
echo "$manifest" | kubectl replace -f - >/dev/null 2>&1 || echo "$manifest" | kubectl create -f - >/dev/null
echo "db-credentials synced from Vault"
