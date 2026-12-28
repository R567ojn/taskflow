# Drill write-up: contracting the schema too early (2026-12-28)

## What I did
Applied the expand migration, deployed taskflow:1.3.0 (reads and writes `title`), then ran `ALTER TABLE tasks DROP COLUMN title;` while pods were serving. This is release 3 of the rename executed before the application stopped using the old column.

## Exact error
`| psycopg2.errors.UndefinedColumn: column "title" of relation "tasks" does not exist`

## User-visible symptom
Every `GET /tasks` and `POST /tasks` returned HTTP 500 (GET/POST x5 samples:  500/500 500/500 500/500 500/500 500/500). Readiness stayed green because `/readyz` only runs `SELECT 1`, so Kubernetes kept sending traffic to broken pods and no pod was restarted or removed.

## Why "just roll back the application" does not work
I rolled the deployment back to 1.2.0 and requests still failed (GET POST: 500 500). A code rollback changes which SQL the pods send, but the old version sends the SQL that reads and writes `title`, and the column is gone. The database change is the only part of a release that cannot be undone by redeploying: dropping the column destroyed its data, and the older application expects it.

## Recovery performed
`ALTER TABLE tasks ADD COLUMN title TEXT; UPDATE tasks SET title = name WHERE title IS NULL;`. It worked only because the expand step had already copied every title into `name`. Without that copy the data would be gone and the only option would be a restore from backup. Service answered 200/201 again 32 seconds after the mistake.

## Rule
Contract only when no running pod (and no rollback target you intend to use) still touches the old column: expand first, switch reads and writes, deploy the version that no longer mentions the column, verify, and drop last.
