# HealthTrack – Patient Symptom Tracker

## Overview

HealthTrack is a small Flask web application for recording patient-reported
symptoms and reviewing each patient's symptom history. It stores records in a
local SQLite database and provides a responsive browser interface.

## Features

- Record symptoms for a patient with a description and severity.
- Validate severity as an integer from 1 to 10.
- Generate timestamps on the backend in UTC using ISO 8601 format.
- View symptom history for an individual patient.
- Display records chronologically, oldest first.
- Use a responsive interface for desktop and mobile screens.
- Show success and error feedback when submitting or loading records.
- Display average daily severity for the last 30 UTC days in a canvas trend chart.

## Technology stack

- Python 3.11
- Flask
- SQLite
- HTML5
- CSS
- Vanilla JavaScript
- pytest

## Project structure

```text
HealthTrack/
├── app.py
├── database/
│   ├── db.py
│   └── schema.sql
├── routes/
│   └── symptom_routes.py
├── services/
│   └── symptom_service.py
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── templates/
│   └── index.html
├── tests/
│   └── test_symptoms.py
├── requirements.txt
└── README.md
```

The SQLite database file, `healthtrack.db`, is created in the project root
when the application initializes. The database and virtual environment are
excluded from version control by `.gitignore`.

## Installation (Windows PowerShell)

1. Clone the repository. Replace the placeholder with the repository's actual
   clone URL:

   ```powershell
   git clone <repository-url>
   cd HealthTrack
   ```

2. Create and activate a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation scripts, use the Python executable in the
   environment directly, or follow your organization's PowerShell policy.

3. Install the project dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## Initialize and run the application

The application calls `init_db()` during startup. This reads
`database/schema.sql` and creates the tables and index if they do not already
exist.

From the activated virtual environment, run:

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. The built-in
Flask server runs in debug mode for local development; do not use that
development configuration as a production server.

## API documentation

All request and response bodies use JSON.

### Create a symptom

`POST /api/symptoms`

Example request:

```json
{
  "patient_id": "patient-001",
  "symptom_description": "Headache after lunch",
  "severity": 4
}
```

Example success response (`201 Created`):

```json
{
  "id": 1,
  "patient_id": "patient-001",
  "symptom_description": "Headache after lunch",
  "severity": 4,
  "timestamp": "2026-11-30T05:30:00+00:00"
}
```

Status codes:

- `201 Created` — the symptom was recorded.
- `400 Bad Request` — the body is missing, invalid, or not a JSON object; a
  required field is missing; or a value fails validation.
- `500 Internal Server Error` — an unexpected server error occurred. The API
  returns a generic error message rather than exception details.

### Get a patient's symptom history

`GET /api/symptoms/<patient_id>`

Example:

```text
GET /api/symptoms/patient-001
```

Example success response (`200 OK`):

```json
[
  {
    "id": 1,
    "patient_id": "patient-001",
    "symptom_description": "Headache after lunch",
    "severity": 4,
    "timestamp": "2026-11-30T05:30:00+00:00"
  }
]
```

The response is a JSON array ordered by timestamp ascending, with record ID
ascending as a tie-breaker.

Status codes:

- `200 OK` — the patient's symptom history was returned (the array may be
  empty).
- `400 Bad Request` — the supplied patient ID fails validation (for example,
  it contains only whitespace).
- `500 Internal Server Error` — an unexpected server error occurred. The API
  returns a generic error message.

## Example patient symptom records

```json
[
  {
    "patient_id": "patient-001",
    "symptom_description": "Mild headache",
    "severity": 2,
    "timestamp": "2026-11-29T09:15:00+00:00"
  },
  {
    "patient_id": "patient-001",
    "symptom_description": "Nausea",
    "severity": 5,
    "timestamp": "2026-11-30T12:40:00+00:00"
  }
]
```

## Run automated tests

With the virtual environment activated, run the tests from the project root:

```powershell
python -m pytest
```

The tests use a temporary SQLite database so they do not write to the
project's `healthtrack.db`.

## Design decisions

- **Flask** keeps the HTTP routes and local web application lightweight and
  straightforward to follow.
- **SQLite** stores the symptom data in a local file and does not require a
  separate database server for this project.
- **Service-based architecture** keeps request handling in the route module
  and symptom validation/database operations in `services/symptom_service.py`.
  This makes the business logic easier to reuse and test.

## Security and validation

- The service validates non-empty patient IDs and symptom descriptions and
  accepts only integer severities from 1 to 10.
- SQL statements use parameters for patient-provided values.
- The frontend inserts symptom descriptions into table cells with
  `textContent` rather than interpreting them as HTML.
- Unexpected API errors return a generic message instead of exposing internal
  exception details.
- This project does not implement user authentication or authorization.
  Patient IDs are identifiers, not access controls. Do not use this sample to
  store real patient information without appropriate access controls, privacy
  protections, and a production security review.
- Debug mode is enabled for local development only and should not be exposed
  in a production deployment.

## AI usage

GitHub Copilot was used to assist with code generation. ChatGPT was used for
code review, debugging guidance, and explanations. Generated code was reviewed,
modified where needed, and tested with the project's pytest suite.