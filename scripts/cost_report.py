# ruff: noqa
"""Requested versus used resources per workload from Prometheus, priced with a reference rate card."""

import datetime, json, math, os, re, sys, urllib.parse, urllib.request

PROM = os.environ["PROM"].rstrip("/")
NS = os.environ.get("NS", "default")
WIN = os.environ.get("WIN", "20m")
OUT_DIR = os.environ.get("OUT", ".")
CPU_RATE, MEM_RATE, HOURS = (
    0.031611,
    0.004237,
    730,
)  # OpenCost default reference rates: $/vCPU-hour, $/GiB-hour
MIB = 1024 * 1024


def q(expr):
    url = f"{PROM}/api/v1/query?" + urllib.parse.urlencode({"query": expr})
    r = json.load(urllib.request.urlopen(url, timeout=40))
    if r.get("status") != "success":
        raise RuntimeError(r)
    return r["data"]["result"]


def vec(expr, key="pod"):
    return {x["metric"].get(key, ""): float(x["value"][1]) for x in q(expr)}


def workload(pod):
    m = re.match(r"^(.*?)(?:-[a-z0-9]{8,10}-[a-z0-9]{5}|-\d+)?$", pod)
    return m.group(1) if m else pod


sel = f'namespace="{NS}"'
use = f'container!="",container!="POD",{sel}'
cpu_req = vec(
    f'sum by (pod) (kube_pod_container_resource_requests{{{sel},resource="cpu"}})'
)
mem_req = vec(
    f'sum by (pod) (kube_pod_container_resource_requests{{{sel},resource="memory"}})'
)
cpu_peak = vec(
    f"max_over_time((sum by (pod) (rate(container_cpu_usage_seconds_total{{{use}}}[2m])))[{WIN}:30s])"
)
cpu_avg = vec(
    f"avg_over_time((sum by (pod) (rate(container_cpu_usage_seconds_total{{{use}}}[2m])))[{WIN}:30s])"
)
mem_peak = vec(
    f"max_over_time((sum by (pod) (container_memory_working_set_bytes{{{use}}}))[{WIN}:30s])"
)
mem_avg = vec(
    f"avg_over_time((sum by (pod) (container_memory_working_set_bytes{{{use}}}))[{WIN}:30s])"
)

pods = sorted(set(cpu_req) | set(mem_req) | set(cpu_peak) | set(mem_peak))
W = {}
for p in pods:
    w = W.setdefault(
        workload(p),
        {
            "pods": 0,
            "cpu_req": 0.0,
            "mem_req": 0.0,
            "cpu_peak": 0.0,
            "cpu_avg": 0.0,
            "mem_peak": 0.0,
            "mem_avg": 0.0,
        },
    )
    w["pods"] += 1
    w["cpu_req"] += cpu_req.get(p, 0)
    w["mem_req"] += mem_req.get(p, 0)
    w["cpu_peak"] = max(w["cpu_peak"], cpu_peak.get(p, 0))
    w["mem_peak"] = max(w["mem_peak"], mem_peak.get(p, 0))
    w["cpu_avg"] += cpu_avg.get(p, 0)
    w["mem_avg"] += mem_avg.get(p, 0)
rows = []
for name, w in sorted(W.items()):
    n = w["pods"]
    req_cpu_pod = w["cpu_req"] / n
    req_mem_pod = w["mem_req"] / n
    prop_cpu = max(10, math.ceil(w["cpu_peak"] * 1000 * 1.3 / 5) * 5)
    prop_mem = max(32, math.ceil(w["mem_peak"] / MIB * 1.3 / 8) * 8)
    cur_cpu_m = req_cpu_pod * 1000
    cur_mem_mi = req_mem_pod / MIB
    under = (w["cpu_peak"] * 1000 > cur_cpu_m > 0) or (
        w["mem_peak"] / MIB > cur_mem_mi > 0
    )
    new_cpu = min(prop_cpu, cur_cpu_m) if cur_cpu_m else prop_cpu
    new_mem = min(prop_mem, cur_mem_mi) if cur_mem_mi else prop_mem
    if under:  # never lower a request that the workload already exceeds
        new_cpu, new_mem = cur_cpu_m, cur_mem_mi
    cost_now = n * (req_cpu_pod * CPU_RATE + req_mem_pod / 2**30 * MEM_RATE) * HOURS
    cost_new = (
        n * (new_cpu / 1000 * CPU_RATE + new_mem * MIB / 2**30 * MEM_RATE) * HOURS
    )
    waste_cpu = max(0.0, (req_cpu_pod - w["cpu_avg"] / n)) * n
    waste_mem = max(0.0, (req_mem_pod - w["mem_avg"] / n)) * n
    rows.append(
        dict(
            prop_cpu=prop_cpu,
            prop_mem=prop_mem,
            name=name,
            pods=n,
            cpu_req_m=cur_cpu_m,
            cpu_peak_m=w["cpu_peak"] * 1000,
            mem_req_mi=cur_mem_mi,
            mem_peak_mi=w["mem_peak"] / MIB,
            new_cpu_m=new_cpu,
            new_mem_mi=new_mem,
            cost_now=cost_now,
            cost_new=cost_new,
            saving=cost_now - cost_new,
            under=under,
            waste_month=(waste_cpu * CPU_RATE + waste_mem / 2**30 * MEM_RATE) * HOURS,
        )
    )

tot_now = sum(r["cost_now"] for r in rows)
tot_new = sum(r["cost_new"] for r in rows)
tot_waste = sum(r["waste_month"] for r in rows)
ns_req = vec(
    'sum by (namespace) (kube_pod_container_resource_requests{resource="memory"})',
    "namespace",
)
ns_use = vec(
    'sum by (namespace) (container_memory_working_set_bytes{container!="",container!="POD"})',
    "namespace",
)
ns_cpu_req = vec(
    'sum by (namespace) (kube_pod_container_resource_requests{resource="cpu"})',
    "namespace",
)
ns_cpu_use = vec(
    'sum by (namespace) (rate(container_cpu_usage_seconds_total{container!="",container!="POD"}[5m]))',
    "namespace",
)

today = datetime.date.today().isoformat()
L = []
a = L.append
a(f"# Cost report ({today})\n")
a("## Method\n")
a(
    f"Requested versus used CPU and memory for every workload in namespace `{NS}`, read from Prometheus (`kube_pod_container_resource_requests`, "
    f"`container_cpu_usage_seconds_total`, `container_memory_working_set_bytes`). Usage is the peak and the average over the last **{WIN}**, "
    "sampled every 30 s, while a steady request load was running against the API. Prices use the OpenCost default reference rate card "
    f"(${CPU_RATE}/vCPU-hour, ${MEM_RATE}/GiB-hour, {HOURS} hours per month). The cluster runs on a laptop, so these dollars are a **model of what the same "
    "requests would cost on a cloud node pool**, not a bill.\n"
)
a("## Measured: requested versus used (per pod)\n")
a(
    "| Workload | Pods | CPU request | CPU peak used | Memory request | Memory peak used | Requested cost / month |"
)
a("|---|---|---|---|---|---|---|")
for r in rows:
    a(
        f"| {r['name']} | {r['pods']} | {r['cpu_req_m']:.0f}m | {r['cpu_peak_m']:.1f}m | {r['mem_req_mi']:.0f}Mi | {r['mem_peak_mi']:.0f}Mi | ${r['cost_now']:.2f} |"
    )
a(
    f"\nRequested cost of `{NS}`: **${tot_now:.2f} / month** (modelled). Cost of the capacity that was requested but not used on average (waste): **${tot_waste:.2f} / month** "
    f"({(100 * tot_waste / tot_now) if tot_now else 0:.0f}% of the requested cost).\n"
)
a("Whole cluster, memory requested versus used (top namespaces):\n")
a("| Namespace | CPU requested | CPU used | Memory requested | Memory used |")
a("|---|---|---|---|---|")
for n in sorted(ns_req, key=lambda k: -ns_req[k])[:8]:
    a(
        f"| {n} | {ns_cpu_req.get(n, 0):.2f} cores | {ns_cpu_use.get(n, 0):.3f} cores | {ns_req[n] / MIB:.0f}Mi | {ns_use.get(n, 0) / MIB:.0f}Mi |"
    )
a("\n## Proposed reduction (TC 16.1)\n")
a(
    "Rule: new request = peak observed usage x 1.3 (headroom), rounded up, with a floor of 10m CPU and 32Mi memory. Limits are not touched. "
    "A request is only ever lowered, never raised, by this table.\n"
)
a("| Workload | CPU now to proposed | Memory now to proposed | Saving / month | Risk |")
a("|---|---|---|---|---|")
for r in rows:
    if r["under"]:
        risk = f"HIGH: observed peak is already above a request, so nothing is lowered; consider raising to about {r['prop_cpu']:.0f}m CPU / {r['prop_mem']:.0f}Mi memory"
    elif r["name"].startswith(("postgres", "redis")):
        risk = "Medium: datastore; cache and working-set growth with data volume, so keep extra headroom"
    else:
        risk = f"Medium: only {WIN} of data, so rare spikes are not represented"
    a(
        f"| {r['name']} | {r['cpu_req_m']:.0f}m to {r['new_cpu_m']:.0f}m | {r['mem_req_mi']:.0f}Mi to {r['new_mem_mi']:.0f}Mi | ${r['saving']:.2f} | {risk} |"
    )
a(
    f"\nProjected saving if all proposals were applied: **${tot_now - tot_new:.2f} / month** ({(100 * (tot_now - tot_new) / tot_now) if tot_now else 0:.0f}%).\n"
)
a("## Why a number in the pull request changes behaviour (TC 16.2, written part)\n")
a(
    "A monthly cloud invoice arrives weeks after the decisions that caused it, is aggregated across teams, and has no author: nobody can connect a line on it to a commit, "
    "so nobody feels responsible. A cost delta printed on the pull request that causes it arrives while the change can still be edited, is attributed to one person, "
    "and is compared with the alternative on the same screen. Feedback that is immediate, attributable and actionable changes behaviour; feedback that is late, shared and abstract does not.\n"
)
a("## What was not done, and why\n")
a(
    f"- TC 16.1 asked for a week of observed usage and for the changes to be applied and load-tested. the observation window is only {WIN} of synthetic load, so the proposals are **not applied**; they are recommendations with the risk stated above.\n"
    "- TC 16.2 (Infracost in the Terraform pipeline) was not done: it needs an Infracost account and API key.\n"
    "- The rate card is a public reference, not the price of any real provider, so absolute dollars are illustrative; the ratios (requested versus used) are the real finding.\n"
)
open(f"{OUT_DIR}/cost-report.md", "w").write("\n".join(L) + "\n")

# reliability versus cost (TC 16.5), priced from the measured baseline
base = tot_now if tot_now else 1.0
M = []
m = M.append
m(f"# Reliability versus cost: 99.9% to 99.99% (TC 16.5, {today})\n")
m("## What the numbers mean\n")
m("| SLO | Allowed downtime per 30 days | Per year |")
m("|---|---|---|")
for slo in (99.0, 99.9, 99.99):
    mins = 30 * 24 * 60 * (1 - slo / 100)
    m(f"| {slo}% | {mins:.1f} min | {mins * 365 / 30 / 60:.2f} h |")
m(
    "\nAt 99.9% the error budget is about 43 minutes a month: a single slow rollback or one failed node drain can spend it. At 99.99% it is about 4 minutes: no human can detect, decide and act inside that, "
    "so every recovery path has to be automatic.\n"
)
m("## What the change would need\n")
m(
    f"Baseline: the requested capacity of the `{NS}` namespace, modelled at **${base:.2f} / month** with the reference rate card (measured in `cost-report.md`). "
    "The multipliers below are assumptions, stated so that they can be argued with:\n"
)
m(
    "| Change | Why it is needed for 99.99% | Assumed cost multiplier | Modelled extra / month |"
)
m("|---|---|---|---|")
items = [
    (
        "Spread workloads over 3 availability zones",
        "a single-zone failure would consume the whole yearly budget",
        0.5,
    ),
    (
        "Redundant database with automatic failover (replica + standby)",
        "the database is the single stateful dependency; a manual failover takes longer than the budget",
        1.0,
    ),
    (
        "Standby capacity (N+1 nodes, headroom for one zone loss)",
        "capacity must already exist when a zone fails; scheduling new nodes takes minutes",
        0.5,
    ),
    (
        "Cross-zone traffic and replication bandwidth",
        "replication and zone-spread traffic is billed",
        0.2,
    ),
    (
        "Automated failover testing (game days) and on-call",
        "unpractised failover does not meet a 4-minute budget",
        0.3,
    ),
]
tot = 0
for a_, b_, c_ in items:
    tot += c_ * base
    m(f"| {a_} | {b_} | +{int(c_ * 100)}% | ${c_ * base:.2f} |")
m(
    f"\nModelled total: roughly **${base + tot:.2f} / month instead of ${base:.2f}** ({(base + tot) / base:.1f}x) for infrastructure alone, before the engineering time to build and rehearse it.\n"
)
m("## How to present it to a product manager\n")
m(
    "Users do not experience the service in isolation: their phone network, their browser and the third-party services behind it fail far more often than four minutes a month, "
    "so past roughly 99.9% most users cannot tell the difference, and the extra nines mainly protect a few high-value moments (checkout, payment, a live event). "
    "The honest proposal is therefore not 'buy 99.99%' but: keep 99.9% for the whole product, and spend the premium only on the one or two user journeys where a four-minute outage has a measurable business cost, "
    "after checking that the dependencies on that path can themselves meet the target (the availability of a chain is the product of its parts).\n"
)
m(
    "Caveat: the multipliers are assumptions, not quotes. Replace them with real provider prices before presenting.\n"
)
open(f"{OUT_DIR}/reliability-vs-cost.md", "w").write("\n".join(M) + "\n")
json.dump(
    {
        "namespace": NS,
        "window": WIN,
        "rows": rows,
        "total_now": tot_now,
        "total_new": tot_new,
        "waste": tot_waste,
    },
    open(f"{OUT_DIR}/cost-data.json", "w"),
    indent=1,
)
print(
    f"workloads={len(rows)} requested=${tot_now:.2f}/mo waste=${tot_waste:.2f}/mo saving=${tot_now - tot_new:.2f}/mo"
)
