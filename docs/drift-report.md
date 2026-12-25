# Fleet drift report (2026-12-25)

A line was added by hand to /etc/nginx/conf.d/taskflow.conf on web1 only. Then: ansible-playbook --check --diff (changes nothing).

~~~
ok: [web2]
ok: [web1]
ok: [web1]
ok: [web2]
ok: [web1]
ok: [web2]
ok: [web2]
ok: [web1]
ok: [web2]
--- before: /etc/nginx/conf.d/taskflow.conf
+++ after: /home/user/.ansible/tmp/ansible-local-124846nffaqsof/tmp7hgx98c1/proxy.conf.j2
-# edited by hand over ssh
changed: [web1]
ok: [web2]
ok: [web1]
changed: [web1]
web1                       : ok=7    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
web2                       : ok=6    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
~~~

## Finding
web1 diverged from its declared configuration (check mode reports changed=2 for web1 and changed=0 for web2). web2 matches the code.

## Proposed schedule and policy
1. Run the playbook in --check --diff mode against the whole fleet every night from the pipeline, and alert when any host reports changed greater than 0.
2. Treat a drift alert like a failing test: the owner either reverts the host with a normal run, or turns the manual change into a pull request within one working day.
3. Direct edits on hosts are allowed only during a declared incident, and are recorded in the incident ticket.
4. For hosts that must never drift, replace them from an image instead of configuring them (see the ADR).
