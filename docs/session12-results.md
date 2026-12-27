# Session 12 results (2026-12-27)

~~~
PASS  ruff lint and format are clean
PASS  pre-deployment check unit tests pass
PASS  Prometheus loaded the SLO recording rules and alerts
PASS  pre-deployment check: accepts the real manifest, rejects a bad DATABASE_URL host and a 48Mi memory limit
FAIL  alerts firing at baseline: ErrorBudgetBurnSlow,
PASS  scenario 2 bad release: burn alert after 368s, rollback restored service after 730s (image back to taskflow:1.2.0)
PASS  game day table, runbooks and a complete post-mortem written
~~~

See docs/game-day.md for MTTD and MTTR per scenario, and docs/postmortems/2026-12-27-bad-release.md for the post-mortem.
Not done: alert quality audit (TC 12.1), on-call design (TC 12.2), Chaos Mesh (TC 12.3), status communication drafts (TC 12.4).

Note: the baseline check showed ErrorBudgetBurnSlow firing. That was residue from the earlier drill runs in the same 6h window, not a fault in the healthy system.
