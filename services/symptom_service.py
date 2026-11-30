from datetime import datetime, timezone
from typing import Any

from database.db import get_db_connection


def create_symptom(
    patient_id: str,
    symptom_description: str,
    severity: int,
) -> dict[str, Any]:
    """Create a symptom log and return the inserted record."""
    if not isinstance(patient_id, str) or not patient_id.strip():
        raise ValueError("patient_id must not be empty.")
    if not isinstance(symptom_description, str) or not symptom_description.strip():
        raise ValueError("symptom_description must not be empty.")
    if isinstance(severity, bool) or not isinstance(severity, int) or not 1 <= severity <= 10:
        raise ValueError("severity must be an integer between 1 and 10.")

    timestamp = datetime.now(timezone.utc).isoformat()
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO symptom_logs (
                patient_id,
                symptom_description,
                severity,
                timestamp
            )
            VALUES (?, ?, ?, ?)
            """,
            (patient_id.strip(), symptom_description.strip(), severity, timestamp),
        )
        connection.commit()
        row = connection.execute(
            """
            SELECT id, patient_id, symptom_description, severity, timestamp
            FROM symptom_logs
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
        if row is None:
            raise RuntimeError("The symptom record could not be retrieved after insertion.")
        return dict(row)
    finally:
        connection.close()


def get_symptoms_by_patient(patient_id: str) -> list[dict[str, Any]]:
    """Return a patient's symptom logs in chronological order."""
    if not isinstance(patient_id, str) or not patient_id.strip():
        raise ValueError("patient_id must not be empty.")

    connection = get_db_connection()
    try:
        rows = connection.execute(
            """
            SELECT id, patient_id, symptom_description, severity, timestamp
            FROM symptom_logs
            WHERE patient_id = ?
            ORDER BY timestamp ASC, id ASC
            """,
            (patient_id.strip(),),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()