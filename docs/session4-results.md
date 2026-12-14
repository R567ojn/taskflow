# Session 4 results (2026-12-13)

~~~
PASS  lint clean
PASS  unit tests + coverage gate
PASS  integration tests (2 passed expected)
PASS  API ready through compose
PASS  2 workers running
PASS  worker completed the task (done=true)
PASS  container file was lost (ephemeral)
PASS  database rows survived (named volume)
PASS  poison message dead-lettered, workers did not crash
~~~

## Ephemerality experiment
A file written to /tmp inside the api container was gone after the container was recreated, because a container's writable layer is destroyed with the container. The database rows survived because Postgres stores them in the named volume dbdata, which lives outside any container and is only removed by 'docker compose down -v'.
