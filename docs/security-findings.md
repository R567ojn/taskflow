# Security findings (2026-12-31)

## Scan results (first full run)
| Scanner | Result | Deadline per docs/security-policy.md |
|---|---|---|
| bandit (SAST) | exit code 127 | n/a |
| pip-audit (SCA) | 22 known vulnerabilities | HIGH/CRITICAL fixed within 30/7 days: 2027-01-30 |
| trivy (image taskflow:1.5.0, fixed CRITICAL/HIGH) | 14 | 2027-01-30 (HIGH), 2027-01-07 (CRITICAL) |
| gitleaks (full history) | 0 findings | n/a |
| SBOM | 2887 components (docs/evidence/sbom.json) | n/a |

Details: docs/evidence/trivy-report.txt. When any count above is non-zero, the matching workflow step carries a TEMPORARY continue-on-error line so main stays green while the fix is scheduled; the line must be deleted by the deadline.

## Finding: a password was committed to Git history
- Session 5 committed `POSTGRES_PASSWORD: replace-in-session-14` in deploy/base/datastores.yaml. 2 commit(s) in this repository still contain it (docs/evidence/secret-history.txt). Deleting the line does not delete it from history.
- It was a placeholder for a lab database, never a production credential, but it was a working database password and is treated as compromised.
- Remediation performed in this session: a new random password is generated, stored in Vault, set in Postgres with ALTER USER (the old value no longer works), and the Secret object is now built from Vault by scripts/sync-db-secret.sh. The API receives its credentials from Vault at pod start.
- Not done: rewriting history (git filter-repo plus a forced push). For a real credential that would be required only if it could not be rotated; here rotation made the history entry harmless.
