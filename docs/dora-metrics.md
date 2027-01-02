# DORA metrics (measured from git history, 2027-01-02)

Window: last 30 days. Sources: the application repository (`main`) and the configuration repository (`taskflow-config`). Every number below was extracted by `scripts/dora.py`-style queries over `git log`; the method is stated next to each one, with how far it can be trusted.

| Metric | Value | Method | Confidence |
|---|---|---|---|
| Deployment frequency | 1 deployments in 30 days (0.2 per week): 0 automated promotions to dev (CI commits on `main`) + 1 promotions in the config repo (1 to prod) | count of commits whose message contains `promote` in both repositories | Medium: a commit is a request to deploy, not proof that it arrived; the lab also deployed by hand during the sessions, which this count misses |
| Lead time for changes | not measurable | no promotion commits found in the window | none |
| Change failure rate | 200% (2 reverts / 1 deployments); reverts in the config repo: 2 | count of commits whose subject starts with `Revert` over deployments | Low: the injected faults of Sessions 12, 13 and 15 were drills, and the aborted canary never reached users, so most failures in this history are deliberate and are listed separately below |
| Time to restore service | see the recovery table below | measured by the game-day poller in Session 12, the rollback drill in Session 13, the self-heal and revert timings in Session 15 | High for the drills (timed by script); they are simulated incidents, not production ones |

## Recovery times measured in the drills

| Drill | Result |
|---|---|
| Session 12 game day: dependency loss, bad release, memory limit | see `docs/session12-results.md` (no matching lines found) |
| Session 13 rollback drill | / Contract too early / 500 on every request until the schema was repaired; application rollback did not help; see docs/postmortems/contract-too-early.md /<br>/ Rollback drill (one run, not three days) / healthy 21s after the bad release, 0 non-200 /<br>PASS  contract-too-early: failed with 500s, app rollback did NOT fix it, schema recovery fixed it in 32s<br>PASS  rollback drill: recovered in 21s with 0 dropped requests (a failed rollout never took capacity away) |
| Session 15 GitOps timings | PASS  self-heal: the manual scale to 6 was reverted to the committed 2 in 10 s, with no human action<br>PASS  rollback by git revert: prod is back on 1.5.0 (31 s after the revert) with no kubectl<br>PASS  bad canary aborted by the SLO analysis in 34 s (Rollout status: Degraded); the stable Service kept answering 200 (10/10)<br>PASS  disaster recovery: prod namespace deleted and rebuilt from Git in 75 s with no kubectl apply (secret restored out of band) |

## Reading these honestly

- The history is that of a **lab** with one author: the frequency is bursty (many deployments during a session, none between), so a per-week average is misleading.
- The change failure rate should be read with the drill list: Session 12 bad release (burn-rate alert after a few minutes), Session 13 contract-too-early (recovered by schema repair), Session 15 bad canary (aborted by analysis before full rollout). These were injected on purpose to measure detection and recovery, so they belong in the recovery table, not in a failure percentage.
- What would make the numbers trustworthy: tag each deployment with the commit SHA of the change it carries (the config-repo promotion message currently carries only the version), and record deployment events from Argo CD instead of inferring them from commits.

