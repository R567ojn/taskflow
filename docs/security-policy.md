# Security policy for the delivery pipeline

## What blocks a merge
| Finding | Action |
|---|---|
| Secret detected by gitleaks | Blocks. Rotate the credential, then remove it. |
| CRITICAL or HIGH vulnerability with a fix available (trivy, pip-audit) | Blocks. Fix by upgrading; no waiting for a release. |
| bandit finding of medium severity or above | Blocks. |
| Expired exception in .trivyignore | Blocks (scripts/check_exceptions.py). |
| MEDIUM vulnerability with a fix | Does not block. Tracked, remediation deadline 90 days. |
| LOW | Tracked in the weekly scheduled run only. |

## Remediation deadlines for tracked findings
CRITICAL 7 days, HIGH 30 days, MEDIUM 90 days from the day the finding is first recorded in docs/security-findings.md.

## Why ignore-unfixed is on
A vulnerability with no fixed version cannot be remediated by the team, so blocking on it stops all delivery without improving security. It is not ignored: the weekly scheduled scan (Monday 03:00 UTC) runs without hiding anything, and any finding that gains a fix becomes blocking on the next run. The decision is reviewed quarterly.

## Exceptions
- Who may grant: the security lead (in this course: the team lead), never the author of the change.
- Maximum duration: 30 days. Renewal needs a new written justification.
- How: add the CVE id to .trivyignore preceded by a comment line "# expires: YYYY-MM-DD owner: NAME reason: TEXT". The pull request needs the security lead's approval.
- Expiry: the pipeline fails the first run after the date. Nobody has to remember.
- exit-code is never set to 0 to get a build green.

## Current state
See docs/security-findings.md for the findings from the first full scan and their deadlines.
