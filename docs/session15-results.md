
# Session 15 (2027-01-02)

~~~
PASS  configuration repository written (environments, Applications, datastores, canary) and every file parses
PASS  config repository pushed to github.com/R567ojn/taskflow-config
PASS  Argo CD is running (4 components); the admin password is saved in ~/argocd-admin-password.txt (not printed)
PASS  datastores Application is Synced and Healthy
PASS  taskflow-prod is Synced and Healthy (argocd: Synced / Healthy), bootstrapped in 130 s
PASS  the GitOps-deployed prod serves reads and writes (fresh database, release 1.5.0)
PASS  self-heal: the manual scale to 6 was reverted to the committed 2 in 10 s, with no human action
PASS  release by pull request: prod moved to 1.5.1 (28 s after the push) with no kubectl
PASS  rollback by git revert: prod is back on 1.5.0 (31 s after the revert) with no kubectl
PASS  prod still serves after the release and the revert
PASS  Argo Rollouts controller is running
PASS  canary app deployed by Argo CD: Rollout is Healthy on taskflow:1.5.0 (117 s)
FAIL  good canary did not finish on 1.5.1
PASS  bad canary aborted by the SLO analysis in 34 s (Rollout status: Degraded); the stable Service kept answering 200 (10/10)
PASS  git revert of the bad release: the Rollout is Healthy on 1.5.1 again
PASS  disaster recovery: prod namespace deleted and rebuilt from Git in 75 s with no kubectl apply (secret restored out of band)
PASS  documented what Git cannot recover: the database row and the Secret (persistent data needs backups; secrets need Vault/External Secrets)
~~~

Config repository: https://github.com/R567ojn/taskflow-config. Evidence: docs/evidence/gitops-selfheal.log, gitops-revert.log, canary.log, dr-prod-namespace.log, argocd-applications.txt; decision record docs/adr/0006-gitops.md.

Adaptations to the manual: (1) the Argo CD URL in the manual has a typo (argoproj/argocd); the real repository is argoproj/argo-cd, and the install needs `--server-side` because the CRDs are too large for a client-side apply. (2) The Application uses two sources (chart from the application repo, values from the config repo) because the manual's `helm.valueFiles` only works when the chart sits in the same path. (3) The lab has no load balancer, so the Ingress is disabled in prod (otherwise the app stays Progressing). (4) Self-heal is demonstrated on the worker Deployment, because the API replicas belong to the HPA. (5) The canary gate uses a probe Job instead of Prometheus because the monitoring stack is switched off in this session to save memory; the Prometheus variant is the same template with a `prometheus` provider.

Not done: TC 15.2 (removing ignoreDifferences to capture the HPA fight), TC 15.3 (multi-environment promotion with PR review and lead-time measurement), TC 15.4 (latency-based canary abort). Only prod, datastores and the canary demo were applied to the cluster; the dev and staging Application files exist in the config repo but are not deployed (memory).

## Correction (2027-01-02)

The first run judged the good canary too early (it read phase Healthy before Argo CD had applied the new image). Re-run with a proper completion check (stable ReplicaSet changed and equals the current one, phase Healthy):
~~~
PASS  good canary: 1.5.2 was promoted step by step (phases: Healthy Progressing Paused) with the SLO analysis passing, fully rolled out in 296 s
PASS  the analysis gate ran and passed (1 successful AnalysisRun, 0 failed since the last abort)
~~~
Evidence: docs/evidence/canary-good.log.
