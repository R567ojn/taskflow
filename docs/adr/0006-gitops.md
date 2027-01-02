# ADR 0006: GitOps (Argo CD) for delivery

Status: accepted. (The manual names this record 0004-gitops.md; 0004 is already the zero-downtime ADR, so it is 0006 here.)

## Decision
Production is reconciled by Argo CD from a separate configuration repository (`R567ojn/taskflow-config`). CI can only write to that repository. Nobody and nothing outside the cluster needs production credentials to deploy.

## Credential blast radius (TC 15.1)
| | Push model (Sessions 7 to 13) | Pull model (this session) |
|---|---|---|
| Who can change production | Anyone holding a kubeconfig able to run `helm upgrade` or `kubectl apply`: engineer workstations, and the CI runner if the deploy were automated | Argo CD inside the cluster; humans change Git, not the cluster |
| Where cluster credentials live | Laptops and (in a CI-deploy design) CI secrets, on a system that runs code from pull requests | Only in the cluster (Argo CD service account) |
| What a CI compromise yields | Production cluster access | Write access to the config repo, which is protected by review and is visible in history |
| Audit trail | Shell history, CI logs | Git history: who, what, when, and the review |
| Drift | Invisible until the next deploy | Detected and corrected continuously (self-heal: 10 s) |

## The case against GitOps (what becomes harder)
- Secrets cannot live in Git: the DB credentials are created out of band, and were lost with the namespace in the disaster drill. Real setups need Vault or External Secrets.
- Git restores configuration, not data: the database row written before the namespace was deleted was gone (backups are a separate system).
- Debugging has an extra hop: a change that "did not apply" may be a sync error, a repo access problem or a fight with another controller (HPA, webhook-injected sidecars); that needs ignoreDifferences and knowledge of who owns each field.
- Releases are asynchronous: a commit is not a deployment, so verification must watch Argo CD health rather than the exit code of a command.
- Bootstrapping is circular: something must install Argo CD first.
- Poor fit: one-off imperative work (data migrations, batch jobs with side effects), tiny single-server setups, edge sites that are often offline, and anything where the target has no API to reconcile.

## Consequences
The Helm chart stays in the application repository; environment values move to the configuration repository. A release is a one-line change of `image.tag`; a rollback is `git revert`. Canary delivery (Argo Rollouts) adds automated abort on an SLO breach.
