USE orms;

-- Run once when upgrading a database created before patient vitals were added.
ALTER TABLE patient
  ADD COLUMN blood_pressure VARCHAR(32) NULL,
  ADD COLUMN heart_rate INT NULL,
  ADD COLUMN temperature DECIMAL(4,1) NULL;
