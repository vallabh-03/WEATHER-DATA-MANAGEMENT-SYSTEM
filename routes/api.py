import csv
import io
from flask import Blueprint, jsonify, request, Response, session
from db import fetch_all, execute_query, placeholder
from services.weather_api import fetch_current_weather, fetch_forecast, WeatherAPIError

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/weather", methods=["GET"])
def api_get_weather():
    city = request.args.get("city", "").strip()
    try:
        data = fetch_current_weather(city)
        return jsonify({"status": "success", "data": data}), 200
    except WeatherAPIError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


@api_bp.route("/forecast", methods=["GET"])
def api_get_forecast():
    city = request.args.get("city", "").strip()
    try:
        data = fetch_forecast(city)
        return jsonify({"status": "success", "city": city.title(), "forecast": data}), 200
    except WeatherAPIError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


@api_bp.route("/history", methods=["GET"])
def api_get_history():
    city = request.args.get("city", "").strip()
    ph = placeholder()
    if city:
        rows = fetch_all(
            f'''SELECT l.city, l.country, w.temperature, w.humidity, w.wind_speed,
                       w.pressure, w.rainfall, w.weather_condition, w.recorded_at
                FROM Weather_Record w
                JOIN Location l ON w.location_id = l.location_id
                WHERE LOWER(l.city) = LOWER({ph})
                ORDER BY w.recorded_at DESC''',
            (city,),
        )
    else:
        rows = fetch_all(
            '''SELECT l.city, l.country, w.temperature, w.humidity, w.wind_speed,
                      w.pressure, w.rainfall, w.weather_condition, w.recorded_at
               FROM Weather_Record w
               JOIN Location l ON w.location_id = l.location_id
               ORDER BY w.recorded_at DESC
               LIMIT 50'''
        )
    return jsonify({"status": "success", "records": rows}), 200


@api_bp.route("/locations", methods=["GET", "POST"])
def api_locations():
    if request.method == "GET":
        rows = fetch_all("SELECT * FROM Location ORDER BY city ASC")
        return jsonify({"status": "success", "locations": rows}), 200

    if session.get("role") != "administrator":
        return jsonify({"status": "error", "message": "Administrator access required."}), 403

    payload = request.get_json(silent=True) or {}
    city = (payload.get("city") or "").strip()
    if not city:
        return jsonify({"status": "error", "message": "City name is required."}), 400
    ph = placeholder()
    loc_id = execute_query(
        f"INSERT INTO Location (city, state, country, latitude, longitude) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})",
        (city, payload.get("state", ""), payload.get("country", ""), float(payload.get("latitude", 0)), float(payload.get("longitude", 0))),
    )
    return jsonify({"status": "success", "location_id": loc_id}), 201


@api_bp.route("/logs", methods=["GET"])
def api_logs():
    if session.get("role") != "administrator":
        return jsonify({"status": "error", "message": "Administrator access required."}), 403
    rows = fetch_all("SELECT * FROM Data_Source_Log ORDER BY retrieved_at DESC LIMIT 100")
    return jsonify({"status": "success", "logs": rows}), 200


@api_bp.route("/reports/export", methods=["GET"])
def api_export_report():
    rows = fetch_all(
        '''SELECT w.record_id, l.city, l.country, w.temperature, w.humidity,
                  w.wind_speed, w.pressure, w.rainfall, w.weather_condition, w.recorded_at
           FROM Weather_Record w
           JOIN Location l ON w.location_id = l.location_id
           ORDER BY w.recorded_at DESC'''
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Record ID", "City", "Country", "Temp (C)", "Humidity (%)", "Wind (km/h)", "Pressure (hPa)", "Rainfall (mm)", "Condition", "Recorded At"])
    for r in rows:
        writer.writerow([r["record_id"], r["city"], r["country"], r["temperature"], r["humidity"], r["wind_speed"], r["pressure"], r["rainfall"], r["weather_condition"], r["recorded_at"]])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=weather_report.csv"},
    )
