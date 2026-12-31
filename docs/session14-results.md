# Session 14 results (2026-12-31)

~~~
WARN  SAST: bandit reported findings (docs/security-findings.md)
WARN  SCA: 22 known vulnerabilities in requirements.txt (tracked in docs/security-findings.md)
WARN  image scan: 14 fixed CRITICAL/HIGH vulnerabilities (docs/security-findings.md)
PASS  SBOM generated (CycloneDX, 2887 components)
PASS  secret scan (gitleaks) ran over the full history: 0 findings recorded
PASS  gate demonstration: vulnerable dependency blocked (exit 1), clean change allowed (exit 0)
PASS  security workflow written and is valid YAML (pinned versions, per-job permissions)
PASS  policy written; exception-expiry check works (docs/security-policy.md, scripts/check_exceptions.py)
WARN  rotation finished but verification inconclusive (healthy=200 old_rejected=0 new_ok=psql: error: connection to server at "postgres" (10.96.42.244), port 5432 failed: Operation timed out)
FAIL  signing (sign=0 verify=0 wrongkey_rejected=1 unsigned_rejected=1)
WARN  SBOM attestation (attest=0 verify=0)
FAIL  Kyverno did not become ready (diagnostics above)
FAIL  baseline policy did not deny the bad pod
PASS  a compliant pod is admitted
FAIL  unsigned image was admitted
PASS  the signed image (same registry, signed digest) is admitted
PASS  taskflow redeploys and serves 200 with the policies enforced
PASS  ruff lint and format clean on the whole repo
PASS  unit tests pass
PASS  private key cosign.key is git-ignored (only cosign.pub is committed)
~~~

Evidence: .github/workflows/security.yml, docs/security-policy.md, docs/security-findings.md, docs/runbooks/cve-response.md, docs/runbooks/secret-rotation.md, docs/evidence/ (sbom.json, cosign-verify.txt, admission-*.txt, rotation-probe.log, secret-history.txt).

Notes: Vault is in dev mode with the dev root token (lab only). The monitoring stack was stopped to free memory and is restarted in Session 16.
Not done: TC 14.3 SHA pinning of third-party actions (version tags used), TC 14.5 Kyverno exception object.

# Session 14, second pass (2026-12-31)

~~~
PASS  credential rotated under load in 57s: 0 non-200 of 270, old password rejected, new one accepted
PASS  image signed and verified by digest; wrong key and unsigned image are rejected
PASS  SBOM attached as a signed CycloneDX attestation and verified
PASS  Kyverno is running
FAIL  baseline policy did not deny the bad pod
PASS  a compliant pod is admitted
FAIL  unsigned image was admitted
PASS  the signed image (same registry, signed digest) is admitted
PASS  taskflow redeploys and serves 200 with the policies enforced
PASS  ruff lint and format clean on the whole repo
PASS  unit tests pass
PASS  private key cosign.key is git-ignored (only cosign.pub is committed)
~~~

Evidence: .github/workflows/security.yml, docs/security-policy.md, docs/security-findings.md, docs/runbooks/cve-response.md, docs/runbooks/secret-rotation.md, docs/evidence/ (sbom.json, cosign-verify.txt, admission-*.txt, rotation-probe.log, secret-history.txt).

Notes: Vault is in dev mode with the dev root token (lab only). The monitoring stack was stopped to free memory and is restarted in Session 16.
Not done: TC 14.3 SHA pinning of third-party actions (version tags used), TC 14.5 Kyverno exception object.

# Session 14, policy migration (2026-12-31)

~~~
PASS  baseline ValidatingPolicy created in the cluster
PASS  signature ImageValidatingPolicy created in the cluster
PASS  a non-compliant pod (nginx:latest) is denied by the baseline policy
PASS  a compliant pod is admitted
PASS  documented exception works: a pod named k6* is admitted even with :latest
PASS  an unsigned image from the lab registry is denied at admission
PASS  the signed image (same registry, signed digest) is admitted
PASS  taskflow redeploys and serves 200 with the policies enforced
PASS  ruff lint and format clean on the whole repo
PASS  unit tests pass
PASS  cosign.key is git-ignored (only cosign.pub is committed)
~~~

Finding: Kyverno v1.20 rejected the legacy ClusterPolicy kind, so the first policies never existed. Rewritten as ValidatingPolicy and ImageValidatingPolicy (ADR 0005).
Not done: TC 14.3 SHA pinning of third-party actions, TC 14.5 Kyverno PolicyException object (exceptions are name patterns in the policy).
