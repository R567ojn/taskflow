# ADR 0002: Package TaskFlow with Helm

Status: accepted

## Context
TaskFlow runs in dev, staging and prod. The environments differ in replica count, autoscaling, disruption budget, log level and ingress host. Copy-pasted YAML per environment is where drift starts. We need one versioned artefact and the environment differences written as data.

## Decision
Use a Helm chart (charts/taskflow) with a base values.yaml and one small override file per environment.

## Comparison with Kustomize
| Criterion | Helm | Kustomize |
|---|---|---|
| Diff for a one-line change | The source diff is one line in a values file, and `helm diff upgrade` shows the rendered cluster change | Overlay patches are readable, but the change often spans a base file and a patch |
| Distributing to another team | A chart is versioned and can be published to a registry | Another team needs the git repository, or must vendor the bases |
| Debugging a template error | Go template errors can be cryptic, mitigated by `helm template` and `helm lint` | Plain YAML merge errors are usually easier to read |
| Conditional resource such as the HPA | `{{ if .Values.autoscaling.enabled }}` | Needs a separate overlay or component per variant |

Note: the Kustomize side of this table is reasoned from the tools' documented behaviour. The three Kustomize overlays were not built in this session.

## Consequences
Positive: one artefact is promoted unchanged across environments; changes can be reviewed as rendered diffs; rollback is one command.

Negative:
- Go templating is harder to read and test than plain YAML, and a bad indent or nindent only shows up on render.
- The values contract becomes an API that must be kept backward compatible.
- Helm tracks release state in the cluster, so an interrupted upgrade can leave a release stuck (fixed with `helm rollback`).
- Engineers must learn two languages (YAML and Go templates).
