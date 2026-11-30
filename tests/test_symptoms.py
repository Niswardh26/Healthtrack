import importlib

import pytest

import database.db as database


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Provide a Flask test client backed by an isolated temporary database."""
    database_path = tmp_path / "healthtrack-test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", database_path)
    database.init_db()

    app_module = importlib.import_module("app")
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client


def test_create_symptom_returns_created_record(client):
    response = client.post(
        "/api/symptoms",
        json={
            "patient_id": "patient-1",
            "symptom_description": "Headache",
            "severity": 4,
        },
    )

    assert response.status_code == 201
    assert response.get_json()["patient_id"] == "patient-1"
    assert response.get_json()["symptom_description"] == "Headache"
    assert response.get_json()["severity"] == 4


def test_create_symptom_rejects_empty_description(client):
    response = client.post(
        "/api/symptoms",
        json={
            "patient_id": "patient-1",
            "symptom_description": "   ",
            "severity": 4,
        },
    )

    assert response.status_code == 400


@pytest.mark.parametrize("severity", [0, 11])
def test_create_symptom_rejects_severity_out_of_range(client, severity):
    response = client.post(
        "/api/symptoms",
        json={
            "patient_id": "patient-1",
            "symptom_description": "Headache",
            "severity": severity,
        },
    )

    assert response.status_code == 400


def test_create_symptom_rejects_missing_required_field(client):
    response = client.post(
        "/api/symptoms",
        json={"patient_id": "patient-1", "symptom_description": "Headache"},
    )

    assert response.status_code == 400


def test_get_symptoms_returns_patient_records_in_timestamp_order(client):
    connection = database.get_db_connection()
    try:
        connection.executemany(
            """
            INSERT INTO symptom_logs (
                patient_id,
                symptom_description,
                severity,
                timestamp
            )
            VALUES (?, ?, ?, ?)
            """,
            [
                ("patient-1", "Latest", 3, "2025-02-01T10:00:00+00:00"),
                ("patient-1", "Earlier same time", 2, "2025-01-01T10:00:00+00:00"),
                ("patient-1", "Earliest", 1, "2024-12-01T10:00:00+00:00"),
                ("patient-1", "Later same time", 4, "2025-01-01T10:00:00+00:00"),
                ("patient-2", "Other patient", 5, "2024-01-01T10:00:00+00:00"),
            ],
        )
        connection.commit()
    finally:
        connection.close()

    response = client.get("/api/symptoms/patient-1")

    assert response.status_code == 200
    symptoms = response.get_json()
    timestamps = [symptom["timestamp"] for symptom in symptoms]
    assert timestamps == sorted(timestamps)
    assert [symptom["symptom_description"] for symptom in symptoms] == [
        "Earliest",
        "Earlier same time",
        "Later same time",
        "Latest",
    ]
    assert all(symptom["patient_id"] == "patient-1" for symptom in symptoms)
def test_patient_can_have_five_symptom_logs_with_unique_timestamps(client):
    for index in range(5):
        response = client.post(
            "/api/symptoms",
            json={
                "patient_id": "patient-1",
                "symptom_description": f"Symptom {index + 1}",
                "severity": index + 1,
            },
        )
        assert response.status_code == 201

    response = client.get("/api/symptoms/patient-1")

    assert response.status_code == 200
    symptoms = response.get_json()

    assert len(symptoms) == 5

    timestamps = [symptom["timestamp"] for symptom in symptoms]
    assert len(set(timestamps)) == 5