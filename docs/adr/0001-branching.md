# ADR 0001: Branching model

Status: accepted

## Context
We ship a web service continuously, and also maintain an on-premises version for two customers who stay on older releases and need security fixes.

## Decision
Trunk-based development on `main` with short-lived branches (merged within a day or two) for the web service. Add **release branches** (`release/1.x`, `release/2.x`) cut from `main` only for the on-premises versions. Fixes land on `main` first and are cherry-picked to the release branches.

## Alternatives considered
- **GitFlow**: long-lived develop and release branches. Rejected for the web service because long-lived branches cause painful merges and slow delivery.
- **Pure trunk-based, no release branches**: rejected because customers on old versions need patches without taking new features.
- **A fork per customer**: rejected because fixes would drift and be applied inconsistently.

## Consequences (negative)
- Cherry-picking fixes to release branches is manual work and can be forgotten.
- Unfinished features need feature flags so `main` is always releasable.
- Maintaining several release branches costs testing time and needs a support policy for how long each is supported.
- Strong automated tests and CI are required, or `main` will break often.
