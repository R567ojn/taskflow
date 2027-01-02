# ruff: noqa
"""DORA metrics from git history: app repo + config repo. Prints what each number means and how reliable it is."""

import datetime, re, statistics, subprocess, sys, os

APP, CFG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DAYS = int(os.environ.get("DAYS", "30"))


def log(repo, *args):
    r = subprocess.run(
        ["git", "-C", repo, "log", *args, "--pretty=%H|%ct|%s"],
        capture_output=True,
        text=True,
    )
    out = []
    for line in r.stdout.splitlines():
        h, ct, s = line.split("|", 2)
        out.append((h, int(ct), s))
    return out


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))] if xs else None


app_all = (
    log(APP, "main")
    if subprocess.run(
        ["git", "-C", APP, "rev-parse", "--verify", "main"], capture_output=True
    ).returncode
    == 0
    else log(APP)
)
cfg_all = log(CFG) if os.path.isdir(os.path.join(CFG, ".git")) else []
now = max([c[1] for c in app_all + cfg_all] or [0]) or int(
    datetime.datetime.now().timestamp()
)
cut = int(datetime.datetime.now().timestamp()) - DAYS * 86400
cut = min(cut, now - DAYS * 86400) if not app_all else cut
win = lambda xs: [c for c in xs if c[1] >= cut]

prom_re = re.compile(r"promote", re.I)
app_prom = [
    c
    for c in win(app_all)
    if prom_re.search(c[2])
    and "deploy" in c[2].lower()
    and not c[2].lower().startswith("revert")
]
cfg_prom = [
    c
    for c in win(cfg_all)
    if prom_re.search(c[2]) and not c[2].lower().startswith("revert")
]
cfg_prod = [c for c in cfg_prom if "prod" in c[2].lower()]
reverts = [c for c in win(app_all) + win(cfg_all) if c[2].lower().startswith("revert")]
cfg_reverts = [c for c in win(cfg_all) if c[2].lower().startswith("revert")]

# lead time: for each automated promotion on main, time since the last change that triggered it (the commit just before)
lead = []
order = sorted(app_all, key=lambda c: c[1])
for i, c in enumerate(order):
    if c in app_prom:
        j = i - 1
        while (
            j >= 0 and prom_re.search(order[j][2]) and "deploy" in order[j][2].lower()
        ):
            j -= 1
        if j >= 0:
            lead.append((c[1] - order[j][1]) / 60)
total_deploys = len(app_prom) + len(cfg_prom)
total_changes = len(win(app_all))
L = []
a = L.append
a(f"# DORA metrics (measured from git history, {datetime.date.today().isoformat()})\n")
a(
    f"Window: last {DAYS} days. Sources: the application repository (`main`) and the configuration repository (`taskflow-config`). Every number below was extracted by `scripts/dora.py`-style queries over `git log`; the method is stated next to each one, with how far it can be trusted.\n"
)
a("| Metric | Value | Method | Confidence |")
a("|---|---|---|---|")
a(
    f"| Deployment frequency | {total_deploys} deployments in {DAYS} days ({total_deploys / max(DAYS / 7, 1):.1f} per week): {len(app_prom)} automated promotions to dev (CI commits on `main`) + {len(cfg_prom)} promotions in the config repo ({len(cfg_prod)} to prod) | count of commits whose message contains `promote` in both repositories | Medium: a commit is a request to deploy, not proof that it arrived; the lab also deployed by hand during the sessions, which this count misses |"
)
if lead:
    a(
        f"| Lead time for changes | median {statistics.median(lead):.1f} min, p90 {pct(lead, 90):.1f} min (n={len(lead)}) | for each automated promotion, time since the preceding change on `main` | Low to medium: with rebase merges the commit time is the merge time, so this measures merge-to-promotion (the CI pipeline), **not** first-commit-to-production. Commit-to-merge time is not included |"
    )
else:
    a(
        "| Lead time for changes | not measurable | no promotion commits found in the window | none |"
    )
cfr = 100 * len(reverts) / total_deploys if total_deploys else 0
a(
    f"| Change failure rate | {cfr:.0f}% ({len(reverts)} reverts / {total_deploys} deployments); reverts in the config repo: {len(cfg_reverts)} | count of commits whose subject starts with `Revert` over deployments | Low: the injected faults of Sessions 12, 13 and 15 were drills, and the aborted canary never reached users, so most failures in this history are deliberate and are listed separately below |"
)
a(
    "| Time to restore service | see the recovery table below | measured by the game-day poller in Session 12, the rollback drill in Session 13, the self-heal and revert timings in Session 15 | High for the drills (timed by script); they are simulated incidents, not production ones |\n"
)
a("## Recovery times measured in the drills\n")
a("| Drill | Result |")
a("|---|---|")
for drill, path, pat in [
    (
        "Session 12 game day: dependency loss, bad release, memory limit",
        "docs/session12-results.md",
        r"^\|\s*[123]\s*\|",
    ),
    ("Session 13 rollback drill", "docs/session13-results.md", r"rollback|recover"),
    (
        "Session 15 GitOps timings",
        "docs/session15-results.md",
        r"self-heal|rollback by git revert|disaster recovery|bad canary",
    ),
]:
    p = os.path.join(APP, path)
    hits = []
    if os.path.exists(p):
        for line in open(p, errors="ignore"):
            if re.search(pat, line, re.I):
                hits.append(line.strip()[:260])
    a(
        f"| {drill} | "
        + (
            "<br>".join(h.replace("|", "/") for h in hits[:4])
            if hits
            else f"see `{path}` (no matching lines found)"
        )
        + " |"
    )
a("\n## Reading these honestly\n")
a(
    "- The history is that of a **lab** with one author: the frequency is bursty (many deployments during a session, none between), so a per-week average is misleading.\n"
    "- The change failure rate should be read with the drill list: Session 12 bad release (burn-rate alert after a few minutes), Session 13 contract-too-early (recovered by schema repair), Session 15 bad canary (aborted by analysis before full rollout). "
    "These were injected on purpose to measure detection and recovery, so they belong in the recovery table, not in a failure percentage.\n"
    "- What would make the numbers trustworthy: tag each deployment with the commit SHA of the change it carries (the config-repo promotion message currently carries only the version), "
    "and record deployment events from Argo CD instead of inferring them from commits.\n"
)
open(OUT, "w").write("\n".join(L) + "\n")
print(
    f"deploys={total_deploys} app_promotions={len(app_prom)} cfg_promotions={len(cfg_prom)} reverts={len(reverts)} lead_n={len(lead)}"
)
