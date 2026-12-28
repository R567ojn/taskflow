-- migrations/003_expand_name.sql
-- EXPAND: safe to run while v1.2.0 is serving. Only additive or relaxing changes.
SET lock_timeout = '5s';
ALTER TABLE tasks ADD COLUMN IF NOT EXISTS name TEXT;
-- Release 1.5.0 will not write title at all, so the old NOT NULL must go first
-- (the manual's sequence omits this and release 3 would fail on every insert).
ALTER TABLE tasks ALTER COLUMN title DROP NOT NULL;
-- Also used as the release-2 backfill: catches rows written by an older instance.
UPDATE tasks SET name = title WHERE name IS NULL;
