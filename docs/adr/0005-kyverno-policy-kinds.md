# ADR 0005: Kyverno policy kinds

Status: accepted

The first version of the admission policies used `kyverno.io/v1 ClusterPolicy`. Kyverno v1.20 removed execution of
the legacy policy types and rejects create/update requests for them, so the policies were silently never installed.
They are now written as `policies.kyverno.io/v1 ValidatingPolicy` (CEL rules) and `ImageValidatingPolicy`
(cosign signature check). Lesson: a policy that is not in the cluster enforces nothing, so every policy change is
followed by a denial test (`docs/evidence/admission-denial-*.txt`).

Lab caveats: the registry is plain HTTP with no transparency log, so the log checks are off for that policy only.
