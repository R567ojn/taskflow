# CI policy

Workflows in this repository: `chart-quality.yml`, `ci.yml`, `security.yml`, `terraform.yml`.

- Every change reaches `main` by pull request; direct pushes are blocked by branch protection.
- Required checks: lint and format, tests, and (for images) build and scan. Security scans report on every pull request.
- A red check is fixed, not bypassed; a deliberate exception needs an owner and an expiry date (see `docs/security-policy.md`).

## Branch protection (read from GitHub on 2027-01-02)

Required status checks on `main`: lint and format, test (shard 1), test (shard 2).
