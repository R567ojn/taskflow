# Runbook: a live credential was pushed to a public repository

1. **Revoke or rotate the credential immediately.** Do this in the provider's console, before anything else. Bots scrape public repos within minutes, so the key must be treated as already stolen. Revoking is the only step that actually removes the attacker's access.
2. **Check for misuse.** Review the provider's audit logs (CloudTrail or equivalent) for the period since the push. This tells us whether it is a leak or a breach, and what to clean up.
3. **Issue a new credential and deploy it.** Store it in a secrets manager or CI secret, never in the repository. This restores service.
4. **Remove the secret from the current code** and add the file pattern to `.gitignore`. This stops the problem recurring.
5. **Rewrite history (optional, last).** Use `git filter-repo` and force push, then ask GitHub to purge cached views. This is cosmetic hygiene only.
6. **Write a short post-incident note** covering the timeline, the cause and the prevention. Add secret scanning such as gitleaks or GitHub push protection.

## Why history rewriting is not first, and not enough
- It does nothing to a key that has already been copied. Clones, forks, caches and scrapers keep their copies, so the key stays compromised.
- It is slow and disruptive: everyone must re-clone, and open pull requests break.
- It gives false confidence that the problem is solved, while the key still works. Only revocation closes the hole.
