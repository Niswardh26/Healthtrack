from datetime import datetime, timedelta, timezone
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
    if (
        isinstance(severity, bool)
        or not isinstance(severity, int)
        or not 1 <= severity <= 10
    ):
        raise ValueError("severity must be an integer between 1 and 10.")

    connection = get_db_connection()

    try:
        # Lock the database for this write operation.
        connection.execute("BEGIN IMMEDIATE")

        timestamp = datetime.now(timezone.utc)

        # Get the most recent timestamp for this patient.
        latest_record = connection.execute(
            """
            SELECT timestamp
            FROM symptom_logs
            WHERE patient_id = ?
            ORDER BY timestamp DESC, id DESC
            LIMIT 1
            """,
            (patient_id.strip(),),
        ).fetchone()

        # Ensure each new record has a unique, increasing timestamp.
        if latest_record is not None:
            latest_timestamp = datetime.fromisoformat(latest_record["timestamp"])

            if timestamp <= latest_timestamp:
                timestamp = latest_timestamp + timedelta(microseconds=1)

        timestamp = timestamp.isoformat()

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
            (
                patient_id.strip(),
                symptom_description.strip(),
                severity,
                timestamp,
            ),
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
            raise RuntimeError(
                "The symptom record could not be retrieved after insertion."
            )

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
