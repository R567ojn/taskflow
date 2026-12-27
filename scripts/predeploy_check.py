"""Pre-deployment check (action item from the bad-release post-mortem).

Rejects manifests that would only fail at runtime:
- a DATABASE_URL whose host is not a Service defined in the manifests being applied
- an API container memory limit below the minimum the app needs to start
"""

import re
import sys

import yaml

MIN_API_MEMORY_MI = 128
UNITS = {
    "Ki": 1 / 1024,
    "Mi": 1,
    "Gi": 1024,
    "K": 1000 / 1048576,
    "M": 1e6 / 1048576,
    "G": 1e9 / 1048576,
}


def memory_mi(value):
    match = re.fullmatch(r"(\d+(?:\.\d+)?)([A-Za-z]*)", str(value))
    if not match:
        return None
    number, unit = match.groups()
    if unit == "":
        return float(number) / 1048576
    return float(number) * UNITS[unit] if unit in UNITS else None


def check_documents(docs):
    services = {d["metadata"]["name"] for d in docs if d and d.get("kind") == "Service"}
    errors = []
    for doc in docs:
        if not doc or doc.get("kind") not in ("Deployment", "StatefulSet"):
            continue
        name = doc["metadata"]["name"]
        for container in doc["spec"]["template"]["spec"].get("containers", []):
            for env in container.get("env") or []:
                if env.get("name") != "DATABASE_URL" or "value" not in env:
                    continue
                found = re.search(r"@([^:/@]+)", env.get("value", ""))
                host = found.group(1) if found else None
                if host is None or ("." not in host and host not in services):
                    errors.append(
                        f"{name}/{container['name']}: DATABASE_URL host {host!r} is not a Service in these manifests"
                    )
            limit = ((container.get("resources") or {}).get("limits") or {}).get(
                "memory"
            )
            if container["name"] == "api" and limit is not None:
                mi = memory_mi(limit)
                if mi is not None and mi < MIN_API_MEMORY_MI:
                    errors.append(
                        f"{name}/api: memory limit {limit} is below the {MIN_API_MEMORY_MI}Mi minimum"
                    )
    return errors


def main(paths):
    docs = []
    for path in paths:
        with open(path) as handle:
            docs.extend(list(yaml.safe_load_all(handle)))
    errors = check_documents(docs)
    for error in errors:
        print("REJECTED:", error)
    if not errors:
        print("OK: manifests pass the pre-deployment check")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
