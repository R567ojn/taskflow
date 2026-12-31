#!/usr/bin/env bash
# Dev-mode Vault keeps its data in memory: after a cluster or Docker restart it is EMPTY and pods that need
# secrets cannot start. This restores it from Secret db-credentials (which always holds the current password).
set -u
V()  { kubectl -n vault exec vault-0 -- env VAULT_TOKEN="${VAULT_TOKEN:-root}" VAULT_ADDR=http://127.0.0.1:8200 vault "$@" </dev/null; }
Vi() { kubectl -n vault exec -i vault-0 -- env VAULT_TOKEN="${VAULT_TOKEN:-root}" VAULT_ADDR=http://127.0.0.1:8200 vault "$@"; }
for i in $(seq 1 60); do [ "$(kubectl -n vault get pod vault-0 -o jsonpath='{.status.phase}' 2>/dev/null)" = Running ] && break; sleep 5; done
for i in $(seq 1 40); do V status >/dev/null 2>&1 && break; sleep 3; done
if V kv get -field=username secret/taskflow/db >/dev/null 2>&1; then echo "vault already seeded"; exit 0; fi
user=$(kubectl get secret db-credentials -o jsonpath='{.data.POSTGRES_USER}' | base64 -d)
pw=$(kubectl get secret db-credentials -o jsonpath='{.data.POSTGRES_PASSWORD}' | base64 -d)
V kv put secret/taskflow/db username="$user" password="$pw" >/dev/null
V auth enable kubernetes >/dev/null 2>&1 || true
V write auth/kubernetes/config kubernetes_host="https://kubernetes.default.svc:443" >/dev/null
printf 'path "secret/data/taskflow/*" { capabilities = ["read"] }\n' | Vi policy write taskflow - >/dev/null
V write auth/kubernetes/role/taskflow bound_service_account_names=taskflow bound_service_account_namespaces=default policies=taskflow ttl=1h >/dev/null
echo "vault re-seeded from db-credentials"
