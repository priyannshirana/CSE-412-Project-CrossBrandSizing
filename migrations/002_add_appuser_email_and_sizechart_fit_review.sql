-- Safe additive migration for login / size-chart notes.
-- Adds nullable columns only; does not modify or delete existing rows.
-- No UNIQUE constraint on email yet (deferred until account requirements are finalized).

ALTER TABLE AppUser
    ADD COLUMN IF NOT EXISTS email VARCHAR(255);

ALTER TABLE SizeChart
    ADD COLUMN IF NOT EXISTS fit_review TEXT;
