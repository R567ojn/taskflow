# Session 3 results (2026-12-13)

| Measure | Naive image | Production image |
|---|---|---|
| Size | 1.77GB | 273MB |
| Rebuild after a source change | 208s | 3s |
| HIGH/CRITICAL findings (all) | 490 | n/a |
| HIGH/CRITICAL findings (fix available) | 171 | 12 |
| SBOM components | | 2879 |

- Runs as UID 10001 (non-root)
- Container health with a database: healthy
- A secret deleted in a later layer was still found inside the saved image (1 match), so deleting a file in a later layer does not remove it.

## Why the rebuilds differ
The naive Dockerfile copies the whole project before installing packages, so any source change invalidates the install layer and every package is downloaded again. The production Dockerfile copies requirements.txt first, installs packages in an earlier stage, and copies the source last, so a source change only rebuilds the final small layer.
