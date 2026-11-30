-- Stores symptom reports for each patient.
CREATE TABLE IF NOT EXISTS symptom_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT NOT NULL,
    symptom_description TEXT NOT NULL,
    severity INTEGER NOT NULL CHECK (severity BETWEEN 1 AND 10),
    timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Supports retrieving a patient's symptom logs in chronological order.
CREATE INDEX IF NOT EXISTS idx_symptom_logs_patient_timestamp
    ON symptom_logs (patient_id, timestamp);