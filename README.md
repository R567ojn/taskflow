# TaskFlow: a DevOps and IT operations portfolio project

A small task API (FastAPI, Postgres, Redis, background worker) used as the subject of a complete delivery and operations platform. The application is deliberately simple; the value of the repository is everything around it.

## What it demonstrates
| Area | Where to look | Evidence |
|---|---|---|
| Git workflow, CI quality gates | `.github/workflows/`, `docs/ci-policy.md` | green and red runs in the pull request history |
| Hardened, scanned, signed image | `Dockerfile`, `docs/security-policy.md` | `docs/evidence/` (SBOM, trivy report, cosign verify) |
| Kubernetes: probes, HPA, PDB, NetworkPolicy, RBAC, quotas | `deploy/`, `charts/taskflow` | `docs/session5-results.md`, `docs/session6-results.md` |
| Infrastructure as code | `infra/`, `packer/`, `ansible/` | `docs/session8-results.md`, `docs/session10-results.md` |
| Observability, SLOs, alerting, incidents | `deploy/monitoring/`, `docs/slo.md`, `docs/runbooks/`, `docs/postmortems/` | game-day timings in `docs/session12-results.md` |
| Zero-downtime delivery and migrations | `migrations/`, `deploy/bluegreen/` | `docs/evidence/rollout.log`, `docs/session13-results.md` |
| DevSecOps: secrets, signing, admission policy | `deploy/policies/`, `scripts/` | `docs/session14-results.md` |
| GitOps and progressive delivery | config repo `R567ojn/taskflow-config`, `docs/adr/0006-gitops.md` | `docs/evidence/gitops-*.log`, `canary*.log`, `dr-prod-namespace.log` |
| Cost and delivery metrics | `docs/cost-report.md`, `docs/dora-metrics.md` | measured data in `docs/evidence/` |

## Architecture
```mermaid
flowchart LR
  dev[Developer] -->|pull request| gh[GitHub: taskflow]
  gh --> ci[CI: lint, test, scan, build, sign]
  ci -->|image tag commit| cfg[GitHub: taskflow-config]
  cfg -->|pulled by| argo[Argo CD in cluster]
  argo --> k8s[Kubernetes: API, worker, Postgres, Redis]
  kyv[Kyverno admission policy] -. denies unsigned / non-compliant .-> k8s
  vault[Vault secrets] --> k8s
  k8s --> prom[Prometheus, Grafana, Loki]
  prom --> alert[Burn-rate alerts and runbooks]
  roll[Argo Rollouts canary + SLO analysis] --> k8s
```

## Run it
```bash
make verify      # lint, format, tests, chart lint and render (no cluster needed)
make bootstrap   # kind cluster + image + datastores + chart (needs docker, kind, kubectl, helm)
make destroy
```
`make bootstrap` has been written but **not yet run from a clean clone on another machine**; see `docs/what-did-not-work.md`.

## Known limitations
The cluster runs locally in kind; cost figures are modelled with a reference rate card; Vault runs in dev mode; several optional task cases are not done (listed in `docs/what-did-not-work.md`). Reusable starting point for other services: `R567ojn/taskflow-template`.

## AI assistance
Most scripts and first drafts were produced with an AI assistant and then run, corrected and understood by the author; see the declaration in `docs/what-did-not-work.md`.
