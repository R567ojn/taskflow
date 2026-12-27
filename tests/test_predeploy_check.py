import yaml

from scripts.predeploy_check import check_documents

GOOD = """
apiVersion: v1
kind: Service
metadata: {name: postgres}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: taskflow}
spec:
  template:
    spec:
      containers:
        - name: api
          env:
            - {name: DATABASE_URL, value: "postgresql://u:p@postgres:5432/db"}
          resources: {limits: {memory: 256Mi}}
"""


def load(text):
    return list(yaml.safe_load_all(text))


def test_good_manifest_passes():
    assert check_documents(load(GOOD)) == []


def test_unknown_database_host_is_rejected():
    errors = check_documents(load(GOOD.replace("@postgres:", "@nonexistent-db:")))
    assert any("nonexistent-db" in e for e in errors)


def test_low_memory_limit_is_rejected():
    errors = check_documents(load(GOOD.replace("256Mi", "48Mi")))
    assert any("48Mi" in e for e in errors)
