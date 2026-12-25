# ADR 0003: Fleet management, mutable versus immutable

Status: accepted

## Context
The same nginx change (a proxy read timeout) was made two ways on the edge tier.

## Measurements from this lab
| | Rerun Ansible on live hosts | Rebuild the image and replace hosts |
|---|---|---|
| Time to complete | 24s for 2 hosts (one setting) | 2s to bake one image, plus the time to replace each host |
| Blast radius if the change is wrong | Every host the play touches, immediately. The template validate step limits this to config errors nginx can detect | None until hosts are replaced; replace one first, check it, then the rest |
| Rollback | Run the previous version of the role again; hosts can have drifted meanwhile | Start the previous image tag; nothing to undo on the host |

## Decision
Use immutable images for stateless tiers such as the edge proxy: build once, test the image, replace hosts, and keep the previous tag for rollback. Use configuration management for hosts that cannot be replaced casually (databases with local disks, legacy applications, network appliances) and for building the images themselves, so one role serves both.

## Consequences
Positive: drift becomes impossible for image-based tiers; rollback is starting the old tag; the same role is reused.
Negative:
- Image builds take longer than a single in-place change.
- A registry and a replacement process are needed.
- Configuration management still needs scheduled --check runs to detect drift on the hosts it manages.
