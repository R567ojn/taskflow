-- migrations/004_contract_title.sql
-- CONTRACT: run ONLY after every pod runs 1.5.0 (name only). Not reversible without the data.
SET lock_timeout = '5s';
ALTER TABLE tasks DROP COLUMN IF EXISTS title;
