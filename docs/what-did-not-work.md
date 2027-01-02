# What did not work

> Draft assembled from the session logs and the fixes recorded in each results file. Read it, correct anything that is not how you remember it, and make sure you can explain every item in the viva.

## Things I could not get working, and why
- **Commit-to-production lead time.** The DORA lead time measures merge-to-promotion only. The config-repo promotion message carries the version, not the commit SHA, so I cannot link an application commit to its production deployment.
- **A week of usage data for right-sizing (TC 16.1).** I measured for ten minutes under synthetic load, and the monitoring stack had been switched off for several sessions to save memory. The right-sizing proposals rest on minutes of data and were **not applied**.
- **Infracost (TC 16.2)** needs an account and API key; not done. **Onboarding a colleague (TC 16.3)**: nobody else has run the template yet, so the "under an hour" claim is untested. **Reproducibility from a clean clone** was never tried on another machine.
- **Other task cases left out:** several optional task cases in Sessions 1 to 14, TC 15.2 to 15.4 (removing `ignoreDifferences`, multi-environment promotion with review, latency-based canary), SHA pinning of third-party GitHub Actions (TC 14.3) and a Kyverno `PolicyException` object (TC 14.5).
- **Prometheus-based canary analysis.** The canary gate uses a probe Job because Prometheus was off during Session 15; the Prometheus variant is documented but not demonstrated.

## Things I got wrong first, and how I found out
- **Docker has no systemd in WSL.** After every restart the daemon was down and the first symptom was confusing connection errors. Fix: start it explicitly and check it at the top of every script.
- **inotify limits.** Prometheus and Grafana crash-looped with "too many open files" until I raised the inotify limits on the host (they reset on every WSL restart, so the scripts set them again).
- **Ingress did not answer through the kind port mapping** because the controller ran on a worker node the mapping does not reach. Found by testing the ingress from inside the cluster; fixed with a port-forward to the controller.
- **Default-deny NetworkPolicies broke my own test pods** (Session 6) and later the blue/green probes (Session 13). Lesson: every new pod needs its allow rule, and a timeout is a policy until proven otherwise.
- **The game-day fault was invisible to the alert (Session 12).** My injected 500s sat outside the metrics middleware, so they were never counted; found when the alert did not fire. Also, a memory limit below the request is rejected by Kubernetes, so the OOM drill needed limit = request.
- **A lost write during the rename migration (Session 13).** `rollout status` returned before the old pods had finished terminating, and an old-version pod wrote a NULL after the backfill, so the contract migration correctly refused. Fix: wait until nothing is Terminating and every pod runs the new image. The manual's expand migration also misses `DROP NOT NULL` on the old column, which I found when the new release could not insert.
- **Admission policies that did not exist (Session 14).** My first Kyverno policies used the legacy `ClusterPolicy` kind, which Kyverno 1.20 rejects; my script hid that error, so a "policy" check passed while nothing was enforced. I only found out because the negative test (a bad pod must be denied) failed. Lesson: always test the denial, never only the happy path, and never silence the output of the step that installs the control.
- **Dev-mode Vault forgets everything on restart**, which left pods stuck in `Init` after the laptop slept. Fix: a reseed script rebuilt from the Kubernetes Secret. Vault in dev mode is a lab device, not a pattern to copy.
- **Broken networking after a Docker restart.** Service IPs timed out until I restarted the three node containers in order; restarting only DNS or kube-proxy was not enough.
- **A race in my own test (Session 15).** My check read "Healthy" from the previous rollout before the new image had been applied and reported a failure that was not real. I changed it to wait for the stable ReplicaSet to change and equal the current one.
- **The manual itself had errors:** a mistyped Argo CD repository, an install that needs server-side apply, a Helm value file layout that only works when the chart is in the same repository. Recording these corrections is part of the work.

## What I would do differently with two more weeks
1. Run the whole thing on a second machine from a clean clone and fix every undocumented step (the paved road is untested until someone else uses it).
2. Keep Prometheus data on a volume and collect a real week of usage, then apply and load-test the right-sized requests.
3. Put the commit SHA into every promotion and record deployments from Argo CD events, so DORA lead time and failure rate are measured rather than inferred.
4. Replace dev-mode Vault with External Secrets or a properly initialised Vault, so secrets survive a namespace deletion (the disaster-recovery drill showed they do not).
5. Add backups for Postgres with a restore test; Git recovers configuration, not data.
6. Run the canary gate on Prometheus with a latency (p99) metric as well as the error rate.

## Declaration of AI assistance
Most scripts, manifests and first drafts of the documents were produced with an AI assistant (Claude) working from the course manual. I ran them on my own machine, read the failures, and the corrections above came from those runs. I am expected to be able to explain any line of this repository.
