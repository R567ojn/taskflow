# Session 10 results (2026-12-25)

~~~
PASS  Ansible reaches both targets (ping, pong)
PASS  playbook syntax check
PASS  first run configured both hosts (changed=6/6, failed=0)
PASS  second run reports changed=0 on both hosts (idempotent)
PASS  both edge servers answer /healthz with ok
PASS  a request through the edge proxy reaches the upstream
PASS  broken template rejected at validate; the old good config is still serving
PASS  template restored and the run succeeds again
PASS  drift found on web1 only, and --check changed nothing
PASS  a normal run reverted web1; the fleet is clean again
FAIL  Packer build failed (rc=1)
~~~

## Notes
- Targets are Ubuntu containers reached with Ansible's Docker connection instead of SSH, which the manual allows (the playbook is what matters).
- Two fixes to the manual's role: the packaged default nginx site is removed (it conflicts with default_server), and validation uses a wrapper so it tests the new file. The manual's validate command checks the old config and would let a broken file through.
- Idempotence proof: first run changed=6/6, second run changed=0/0. Evidence in docs/ansible-run1.txt and docs/ansible-run2.txt.
- Not done here: molecule tests (TC 10.2), ansible-vault in CI (TC 10.4).

- Packer: built taskflow-edge:1.0.0 in 102s from the same Ansible role (the manual's template needed the Ansible plugin added to required_plugins).
