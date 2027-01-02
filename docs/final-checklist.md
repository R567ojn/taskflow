# Final checklist (generated from the repository)

| Requirement | Evidence files | Present | Still to do |
|---|---|---|---|
| Reproducible from a clean clone | `Makefile` | yes | a partner must run `make bootstrap` (not done yet) |
| CI with quality gates | `.github/workflows/*.yml` | yes | add the green run URL and a red run that a gate stopped |
| Hardened, scanned, signed image | `Dockerfile`, `docs/evidence/sbom.json`, `docs/evidence/cosign-verify.txt` | yes |  |
| Kubernetes deployment with probes | `deploy/base/taskflow.yaml`, `docs/session5-results.md` | yes |  |
| Autoscaling, PDB, NetworkPolicy, RBAC, quotas | `charts/taskflow/templates/hpa.yaml`, `charts/taskflow/templates/pdb.yaml`, `deploy/**/*network*`, `docs/session6-results.md` | yes |  |
| Chart with three environments | `charts/taskflow/values-dev.yaml`, `charts/taskflow/values-staging.yaml`, `charts/taskflow/values-prod.yaml` | yes |  |
| IaC with remote locked state | `infra/environments/*` | yes | see docs/session8-results.md |
| TLS ingress with automated renewal | `charts/taskflow/templates/ingress.yaml`, `docs/session9-results.md` | yes |  |
| Observability with SLIs and SLOs | `docs/slo.md`, `docs/session11-results.md` | yes |  |
| Incident practice | `docs/session12-results.md`, `docs/postmortems/*.md` | yes |  |
| Zero-downtime deployment and migration | `docs/evidence/rollout.log`, `migrations/*.sql` | yes |  |
| Security gates and managed secrets | `docs/security-policy.md`, `deploy/policies/baseline.yaml`, `docs/evidence/admission-denial-baseline.txt` | yes |  |
| GitOps with automated canary | `docs/adr/0006-gitops.md`, `docs/evidence/canary.log`, `docs/evidence/gitops-revert.log` | yes |  |
| Cost analysis | `docs/cost-report.md` | yes |  |
| Measured DORA metrics | `docs/dora-metrics.md` | yes |  |
| What did not work | `docs/what-did-not-work.md` | yes |  |
| directory `ansible/` | | yes | |
| directory `packer/` | | yes | |
| directory `infra/` | | yes | |
| directory `deploy/` | | yes | |
| directory `migrations/` | | yes | |
| directory `tests/` | | yes | |
| directory `src/` | | yes | |
