from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

try:
    from config import API_HOST, API_PORT, DEBUG
    from services.analysis import build_dashboard_payload
    from services.dwlr_service import DWLRService
except ImportError:
    from backend.config import API_HOST, API_PORT, DEBUG
    from backend.services.analysis import build_dashboard_payload
    from backend.services.dwlr_service import DWLRService


app = Flask(__name__)
CORS(app)

dwlr_service = DWLRService()
FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/dashboard")
def dashboard_page():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/assets/<path:filename>")
def frontend_assets(filename: str):
    return send_from_directory(ASSETS_DIR, filename)


@app.get("/api/health")
def health() -> tuple:
    return jsonify({"message": "Groundwater DWLR API is running"}), 200


@app.get("/api/dashboard")
def dashboard() -> tuple:
    limit = request.args.get("limit", default=48, type=int)
    simulate = request.args.get("simulate", default="true").lower() != "false"

    if simulate:
        dwlr_service.simulate_new_reading()

    frame = dwlr_service.get_dataset()
    payload = build_dashboard_payload(frame, limit=limit)
    return jsonify(payload), 200


@app.post("/api/simulate")
def simulate() -> tuple:
    reading = dwlr_service.simulate_new_reading()
    return jsonify({"message": "New simulated DWLR reading created", "reading": reading}), 201


@app.get("/api/readings")
def readings() -> tuple:
    limit = request.args.get("limit", default=25, type=int)
    frame = dwlr_service.get_dataset().tail(limit)
    records = frame.assign(
        timestamp=lambda df: df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    ).to_dict(orient="records")
    return jsonify({"count": len(records), "readings": records}), 200


@app.get("/api/alerts")
def alerts() -> tuple:
    payload = build_dashboard_payload(dwlr_service.get_dataset(), limit=24)
    return jsonify({"alerts": payload["alerts"], "current_status": payload["summary"]["status"]}), 200


@app.errorhandler(404)
def not_found(_error) -> tuple:
    return (
        jsonify(
            {
                "error": "Not Found",
                "message": "Open the dashboard at / or /dashboard, or use the API routes under /api/.",
            }
        ),
        404,
    )


if __name__ == "__main__":
    app.run(host=API_HOST, port=API_PORT, debug=DEBUG)
