# Session 13 results (2026-12-28)

| Measurement | Result |
|---|---|
| Rolling update, naive settings (maxUnavailable 2, no readiness, no preStop) | 4 non-200 of 51 requests |
| Rolling update, fixed settings | 0 non-200 of 133 requests, rollout took 14s |
| Three-release rename under load | reads: 0 non-200 of 591; writes: 0 failed, 0 of 381 acknowledged writes missing |
| Contract too early | 500 on every request until the schema was repaired; application rollback did not help; see docs/postmortems/contract-too-early.md |
| Rollback drill (one run, not three days) | healthy 21s after the bad release, 0 non-200 |
| Blue/green cutover | first green reply 470 ms after the Service patch, 0 non-200 of 223 probes; costs a second full set of pods while both exist |

Corrections to the manual: the expand migration must also drop NOT NULL on title (otherwise release 1.5.0 cannot insert), and the contract migration runs after 1.5.0 is fully deployed, because 1.4.0 still writes title.

~~~
PASS  three application versions built and loaded into kind
PASS  migrations/ holds 001, 003 and 004
PASS  rolling update with the fixed settings: 0 non-200 out of 133 requests (naive settings: 4 of 51)
PASS  contract-too-early: failed with 500s, app rollback did NOT fix it, schema recovery fixed it in 32s
PASS  three-release rename: 0 non-200 reads out of 591
PASS  no lost writes: 381 acknowledged, 0 missing, 0 failed
PASS  title column is gone and the API contract (id, title, done) is unchanged
PASS  rollback drill: recovered in 21s with 0 dropped requests (a failed rollout never took capacity away)
PASS  blue/green cutover in 470 ms with 0 dropped probes, rollback by the same command (rolling update took 14s)
PASS  ruff lint and format clean on the whole repo
PASS  all unit tests pass on release 1.5.0 (including the rename and migration tests)
PASS  cluster serves the committed manifest (taskflow:1.5.0)
~~~

Not done: TC 13.1 over three days, TC 13.2 (million-row table), TC 13.3, TC 13.4.
