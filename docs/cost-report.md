# Cost report (2027-01-02)

## Method

Requested versus used CPU and memory for every workload in namespace `default`, read from Prometheus (`kube_pod_container_resource_requests`, `container_cpu_usage_seconds_total`, `container_memory_working_set_bytes`). Usage is the peak and the average over the last **10m**, sampled every 30 s, while a steady request load was running against the API. Prices use the OpenCost default reference rate card ($0.031611/vCPU-hour, $0.004237/GiB-hour, 730 hours per month). The cluster runs on a laptop, so these dollars are a **model of what the same requests would cost on a cloud node pool**, not a bill.

## Measured: requested versus used (per pod)

| Workload | Pods | CPU request | CPU peak used | Memory request | Memory peak used | Requested cost / month |
|---|---|---|---|---|---|---|
| control | 1 | 100m | 0.0m | 128Mi | 0Mi | $2.69 |
| postgres | 1 | 100m | 61.2m | 256Mi | 58Mi | $3.08 |
| redis | 1 | 50m | 32.9m | 64Mi | 9Mi | $1.35 |
| taskflow | 12 | 100m | 695.5m | 128Mi | 71Mi | $32.33 |
| taskflow-worker | 2 | 50m | 0.2m | 96Mi | 23Mi | $2.89 |

Requested cost of `default`: **$42.34 / month** (modelled). Cost of the capacity that was requested but not used on average (waste): **$13.75 / month** (32% of the requested cost).

Whole cluster, memory requested versus used (top namespaces):

| Namespace | CPU requested | CPU used | Memory requested | Memory used |
|---|---|---|---|---|
| default | 1.55 cores | 0.835 cores | 2176Mi | 723Mi |
| monitoring | 0.00 cores | 0.291 cores | 712Mi | 1224Mi |
| kube-system | 1.25 cores | 0.574 cores | 590Mi | 1269Mi |
| kyverno | 0.40 cores | 1.311 cores | 320Mi | 234Mi |
| ingress-nginx | 0.10 cores | 0.006 cores | 90Mi | 110Mi |

## Proposed reduction (TC 16.1)

Rule: new request = peak observed usage x 1.3 (headroom), rounded up, with a floor of 10m CPU and 32Mi memory. Limits are not touched. A request is only ever lowered, never raised, by this table.

| Workload | CPU now to proposed | Memory now to proposed | Saving / month | Risk |
|---|---|---|---|---|
| control | 100m to 10m | 128Mi to 32Mi | $2.37 | Medium: only 10m of data, so rare spikes are not represented |
| postgres | 100m to 80m | 256Mi to 80Mi | $0.99 | Medium: datastore; cache and working-set growth with data volume, so keep extra headroom |
| redis | 50m to 45m | 64Mi to 32Mi | $0.21 | Medium: datastore; cache and working-set growth with data volume, so keep extra headroom |
| taskflow | 100m to 100m | 128Mi to 128Mi | $0.00 | HIGH: observed peak is already above a request, so nothing is lowered; consider raising to about 905m CPU / 96Mi memory |
| taskflow-worker | 50m to 10m | 96Mi to 32Mi | $2.23 | Medium: only 10m of data, so rare spikes are not represented |

Projected saving if all proposals were applied: **$5.80 / month** (14%).

## Why a number in the pull request changes behaviour (TC 16.2, written part)

A monthly cloud invoice arrives weeks after the decisions that caused it, is aggregated across teams, and has no author: nobody can connect a line on it to a commit, so nobody feels responsible. A cost delta printed on the pull request that causes it arrives while the change can still be edited, is attributed to one person, and is compared with the alternative on the same screen. Feedback that is immediate, attributable and actionable changes behaviour; feedback that is late, shared and abstract does not.

## What was not done, and why

- TC 16.1 asked for a week of observed usage and for the changes to be applied and load-tested. the observation window is only 10m of synthetic load, so the proposals are **not applied**; they are recommendations with the risk stated above.
- TC 16.2 (Infracost in the Terraform pipeline) was not done: it needs an Infracost account and API key.
- The rate card is a public reference, not the price of any real provider, so absolute dollars are illustrative; the ratios (requested versus used) are the real finding.

