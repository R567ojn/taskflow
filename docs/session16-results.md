
# Session 16 (2027-01-02)

~~~
PASS  monitoring stack is running (Prometheus ready)
PASS  cost report written from measured data (docs/cost-report.md), with proposed right-sizing and risks
PASS  reliability versus cost trade-off written (docs/reliability-vs-cost.md)
WARN  OpenCost installed but returned no allocation data yet; the cost report uses the Prometheus model instead
PASS  DORA metrics extracted from git history with the method and its limits (docs/dora-metrics.md)
PASS  template repository built: renames cleanly, chart lints and renders, every manifest parses
PASS  template published at github.com/R567ojn/taskflow-template (marked as a template repository)
PASS  at least six ADRs (6)
PASS  at least four runbooks (6)
PASS  at least two post-mortems (4)
PASS  Makefile parses (bootstrap, verify, destroy)
PASS  README with architecture diagram, evidence map, run instructions and limitations written
PASS  make verify passes (lint, format, tests, chart lint for dev, staging and prod)
FAIL  gitleaks found something in the working tree
PASS  no private key or .env file is staged
~~~

Produced: docs/cost-report.md, docs/reliability-vs-cost.md, docs/dora-metrics.md, docs/what-did-not-work.md, docs/interview-walkthrough.md, docs/final-checklist.md, README.md, Makefile, scripts/cost_report.py, scripts/dora.py; template repository R567ojn/taskflow-template.
Not done: TC 16.2 (Infracost, needs an account), TC 16.3 (a colleague has not used the template yet), right-sizing was not applied (short observation window), make bootstrap not run on a second machine.
