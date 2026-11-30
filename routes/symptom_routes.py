from flask import Blueprint, current_app, jsonify, request

from services.symptom_service import create_symptom, get_symptoms_by_patient


symptom_bp = Blueprint("symptom", __name__)


@symptom_bp.route("/api/symptoms", methods=["POST"])
def add_symptom():
    """Create a symptom record from a JSON request."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    required_fields = ("patient_id", "symptom_description", "severity")
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify(
            {"error": f"Missing required fields: {', '.join(missing_fields)}."}
        ), 400

    try:
        symptom = create_symptom(
            patient_id=data["patient_id"],
            symptom_description=data["symptom_description"],
            severity=data["severity"],
        )
        return jsonify(symptom), 201
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        current_app.logger.exception("Unexpected error while creating a symptom.")
        return jsonify({"error": "An unexpected server error occurred."}), 500


@symptom_bp.route("/api/symptoms/<patient_id>", methods=["GET"])
def list_patient_symptoms(patient_id: str):
    """Return a patient's symptom records from oldest to newest."""
    try:
        symptoms = get_symptoms_by_patient(patient_id)
        return jsonify(symptoms), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        current_app.logger.exception("Unexpected error while retrieving symptoms.")
        return jsonify({"error": "An unexpected server error occurred."}), 500