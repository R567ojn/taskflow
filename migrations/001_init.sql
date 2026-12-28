-- migrations/001_init.sql: the schema release 1.2.0 creates on startup (kept here as the baseline)
CREATE TABLE IF NOT EXISTS tasks (
  id SERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  done BOOLEAN NOT NULL DEFAULT false
);
