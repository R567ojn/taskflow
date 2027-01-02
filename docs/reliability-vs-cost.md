# Reliability versus cost: 99.9% to 99.99% (TC 16.5, 2027-01-02)

## What the numbers mean

| SLO | Allowed downtime per 30 days | Per year |
|---|---|---|
| 99.0% | 432.0 min | 87.60 h |
| 99.9% | 43.2 min | 8.76 h |
| 99.99% | 4.3 min | 0.88 h |

At 99.9% the error budget is about 43 minutes a month: a single slow rollback or one failed node drain can spend it. At 99.99% it is about 4 minutes: no human can detect, decide and act inside that, so every recovery path has to be automatic.

## What the change would need

Baseline: the requested capacity of the `default` namespace, modelled at **$42.34 / month** with the reference rate card (measured in `cost-report.md`). The multipliers below are assumptions, stated so that they can be argued with:

| Change | Why it is needed for 99.99% | Assumed cost multiplier | Modelled extra / month |
|---|---|---|---|
| Spread workloads over 3 availability zones | a single-zone failure would consume the whole yearly budget | +50% | $21.17 |
| Redundant database with automatic failover (replica + standby) | the database is the single stateful dependency; a manual failover takes longer than the budget | +100% | $42.34 |
| Standby capacity (N+1 nodes, headroom for one zone loss) | capacity must already exist when a zone fails; scheduling new nodes takes minutes | +50% | $21.17 |
| Cross-zone traffic and replication bandwidth | replication and zone-spread traffic is billed | +20% | $8.47 |
| Automated failover testing (game days) and on-call | unpractised failover does not meet a 4-minute budget | +30% | $12.70 |

Modelled total: roughly **$148.19 / month instead of $42.34** (3.5x) for infrastructure alone, before the engineering time to build and rehearse it.

## How to present it to a product manager

Users do not experience the service in isolation: their phone network, their browser and the third-party services behind it fail far more often than four minutes a month, so past roughly 99.9% most users cannot tell the difference, and the extra nines mainly protect a few high-value moments (checkout, payment, a live event). The honest proposal is therefore not 'buy 99.99%' but: keep 99.9% for the whole product, and spend the premium only on the one or two user journeys where a four-minute outage has a measurable business cost, after checking that the dependencies on that path can themselves meet the target (the availability of a chain is the product of its parts).

Caveat: the multipliers are assumptions, not quotes. Replace them with real provider prices before presenting.

