from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from db import init_db, fetch_all, fetch_one, execute_query, placeholder
from routes.api import api_bp
from services.weather_api import fetch_current_weather, fetch_forecast, WeatherAPIError

app = Flask(__name__)
app.config.from_object(Config)
app.register_blueprint(api_bp)


@app.route("/", methods=["GET", "POST"])
def index():
    weather_data = None
    forecast_data = []
    if request.method == "POST":
        city = request.form.get("city", "").strip()
        try:
            weather_data = fetch_current_weather(city)
            forecast_data = fetch_forecast(city)
        except WeatherAPIError as exc:
            flash(str(exc), "danger")
    recent_records = fetch_all(
        '''SELECT l.city, w.temperature, w.humidity, w.wind_speed, w.pressure, w.weather_condition, w.recorded_at
           FROM Weather_Record w JOIN Location l ON w.location_id = l.location_id
           ORDER BY w.recorded_at DESC LIMIT 5'''
    )
    return render_template("index.html", weather=weather_data, forecast=forecast_data, recent_records=recent_records)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        ph = placeholder()
        user = fetch_one(f"SELECT * FROM User WHERE LOWER(email) = {ph}", (email,))
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("index"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        ph = placeholder()
        if not name or not email or not password:
            flash("All fields are required.", "warning")
            return render_template("register.html")
        if fetch_one(f"SELECT user_id FROM User WHERE LOWER(email) = {ph}", (email,)):
            flash("An account with this email already exists.", "warning")
            return render_template("register.html")
        execute_query(
            f"INSERT INTO User (name, email, password_hash, role) VALUES ({ph}, {ph}, {ph}, {ph})",
            (name, email, generate_password_hash(password), "registered_user"),
        )
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("index"))


@app.route("/history")
def history():
    city = request.args.get("city", "").strip()
    ph = placeholder()
    if city:
        records = fetch_all(
            f'''SELECT l.city, l.country, w.temperature, w.humidity, w.wind_speed, w.pressure, w.rainfall, w.weather_condition, w.recorded_at
                FROM Weather_Record w JOIN Location l ON w.location_id = l.location_id
                WHERE LOWER(l.city) = LOWER({ph}) ORDER BY w.recorded_at DESC''',
            (city,),
        )
    else:
        records = fetch_all(
            '''SELECT l.city, l.country, w.temperature, w.humidity, w.wind_speed, w.pressure, w.rainfall, w.weather_condition, w.recorded_at
               FROM Weather_Record w JOIN Location l ON w.location_id = l.location_id
               ORDER BY w.recorded_at DESC LIMIT 50'''
        )
    return render_template("history.html", records=records, city=city)


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if session.get("role") != "administrator":
        flash("Access denied: Administrator privileges required.", "danger")
        return redirect(url_for("login"))
    if request.method == "POST":
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        country = request.form.get("country", "").strip()
        if city:
            ph = placeholder()
            execute_query(
                f"INSERT INTO Location (city, state, country, latitude, longitude) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})",
                (city, state, country, 0.0, 0.0),
            )
            flash(f"Location '{city}' added.", "success")
    users = fetch_all("SELECT user_id, name, email, role FROM User ORDER BY user_id ASC")
    locations = fetch_all("SELECT * FROM Location ORDER BY location_id DESC")
    logs = fetch_all("SELECT * FROM Data_Source_Log ORDER BY retrieved_at DESC LIMIT 25")
    return render_template("admin.html", users=users, locations=locations, logs=logs)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
