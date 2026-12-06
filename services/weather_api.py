from datetime import datetime, timedelta
import requests
from config import Config
from db import execute_query, fetch_one, placeholder


class WeatherAPIError(Exception):
    pass


def log_api_request(source_name: str, status: str, message: str):
    ph = placeholder()
    execute_query(
        f"INSERT INTO Data_Source_Log (source_name, request_status, message) VALUES ({ph}, {ph}, {ph})",
        (source_name, status, message[:490]),
    )


def get_or_create_location(city: str, state: str = "", country: str = "", lat: float = 0.0, lon: float = 0.0) -> int:
    ph = placeholder()
    existing = fetch_one(f"SELECT location_id FROM Location WHERE LOWER(city) = LOWER({ph})", (city.strip(),))
    if existing:
        return existing["location_id"]
    return execute_query(
        f"INSERT INTO Location (city, state, country, latitude, longitude) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})",
        (city.strip().title(), state, country, lat, lon),
    )


def validate_weather_payload(data: dict) -> dict:
    main = data.get("main") or {}
    wind = data.get("wind") or {}
    weather_list = data.get("weather") or [{}]
    rain = data.get("rain") or {}
    if "temp" not in main or "humidity" not in main or "pressure" not in main:
        raise WeatherAPIError("Incomplete weather fields returned by API.")
    return {
        "city": data.get("name", "Unknown"),
        "country": (data.get("sys") or {}).get("country", ""),
        "latitude": (data.get("coord") or {}).get("lat", 0.0),
        "longitude": (data.get("coord") or {}).get("lon", 0.0),
        "temperature": round(float(main["temp"]), 2),
        "humidity": round(float(main["humidity"]), 2),
        "pressure": round(float(main["pressure"]), 2),
        "wind_speed": round(float(wind.get("speed", 0.0)) * 3.6, 2),
        "rainfall": round(float(rain.get("1h", 0.0)), 2),
        "weather_condition": str(weather_list[0].get("description", "Clear")).title(),
    }


def fetch_current_weather(city: str) -> dict:
    city = (city or "").strip()
    if not city or len(city) < 2:
        raise WeatherAPIError("Please enter a valid city name.")

    api_key = Config.OPENWEATHER_API_KEY
    if not api_key:
        # Offline/demo fallback when API key is not configured
        sample = {
            "name": city.title(),
            "sys": {"country": "IN"},
            "coord": {"lat": 16.3067, "lon": 80.4365},
            "main": {"temp": 28.0, "humidity": 65.0, "pressure": 1012.0},
            "wind": {"speed": 3.33},
            "rain": {"1h": 0.0},
            "weather": [{"description": "Partly Cloudy"}],
        }
        parsed = validate_weather_payload(sample)
        loc_id = get_or_create_location(parsed["city"], "", parsed["country"], parsed["latitude"], parsed["longitude"])
        ph = placeholder()
        execute_query(
            f'''INSERT INTO Weather_Record
                (location_id, temperature, humidity, wind_speed, pressure, rainfall, weather_condition)
                VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})''',
            (loc_id, parsed["temperature"], parsed["humidity"], parsed["wind_speed"], parsed["pressure"], parsed["rainfall"], parsed["weather_condition"]),
        )
        log_api_request("OpenWeatherMap (Demo Mode)", "SUCCESS", f"Fetched sample weather for {parsed['city']}")
        parsed["location_id"] = loc_id
        return parsed

    try:
        resp = requests.get(
            f"{Config.OPENWEATHER_BASE_URL}/weather",
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=10,
        )
        if resp.status_code == 404:
            log_api_request("OpenWeatherMap", "FAILED", f"City not found: {city}")
            raise WeatherAPIError(f"City '{city}' was not found.")
        resp.raise_for_status()
        parsed = validate_weather_payload(resp.json())
        loc_id = get_or_create_location(parsed["city"], "", parsed["country"], parsed["latitude"], parsed["longitude"])
        ph = placeholder()
        execute_query(
            f'''INSERT INTO Weather_Record
                (location_id, temperature, humidity, wind_speed, pressure, rainfall, weather_condition)
                VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})''',
            (loc_id, parsed["temperature"], parsed["humidity"], parsed["wind_speed"], parsed["pressure"], parsed["rainfall"], parsed["weather_condition"]),
        )
        log_api_request("OpenWeatherMap", "SUCCESS", f"Retrieved current weather for {parsed['city']}")
        parsed["location_id"] = loc_id
        return parsed
    except requests.RequestException as exc:
        log_api_request("OpenWeatherMap", "ERROR", str(exc))
        raise WeatherAPIError("Unable to reach external Weather API. Please try again.") from exc


def fetch_forecast(city: str) -> list:
    city = (city or "").strip()
    if not city:
        raise WeatherAPIError("City name is required for forecast.")

    api_key = Config.OPENWEATHER_API_KEY
    loc_id = get_or_create_location(city)
    ph = placeholder()

    if not api_key:
        base_date = datetime.now().date()
        forecasts = []
        for i in range(1, 6):
            f_date = (base_date + timedelta(days=i)).isoformat()
            item = {
                "forecast_date": f_date,
                "min_temperature": round(23.0 + (i % 3), 1),
                "max_temperature": round(30.0 + (i % 3), 1),
                "weather_condition": ["Partly Cloudy", "Clear Sky", "Light Breeze", "Scattered Clouds", "Sunny"][i - 1],
            }
            execute_query(
                f"INSERT INTO Forecast (location_id, forecast_date, min_temperature, max_temperature, weather_condition) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})",
                (loc_id, item["forecast_date"], item["min_temperature"], item["max_temperature"], item["weather_condition"]),
            )
            forecasts.append(item)
        log_api_request("OpenWeatherMap Forecast (Demo Mode)", "SUCCESS", f"Generated 5-day forecast for {city}")
        return forecasts

    try:
        resp = requests.get(
            f"{Config.OPENWEATHER_BASE_URL}/forecast",
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=10,
        )
        resp.raise_for_status()
        raw_list = resp.json().get("list", [])
        daily = {}
        for entry in raw_list:
            day = entry["dt_txt"].split(" ")[0]
            temp = float(entry["main"]["temp"])
            cond = entry["weather"][0]["description"].title()
            if day not in daily:
                daily[day] = {"min": temp, "max": temp, "cond": cond}
            else:
                daily[day]["min"] = min(daily[day]["min"], temp)
                daily[day]["max"] = max(daily[day]["max"], temp)

        forecasts = []
        for day, vals in list(daily.items())[:5]:
            item = {
                "forecast_date": day,
                "min_temperature": round(vals["min"], 2),
                "max_temperature": round(vals["max"], 2),
                "weather_condition": vals["cond"],
            }
            execute_query(
                f"INSERT INTO Forecast (location_id, forecast_date, min_temperature, max_temperature, weather_condition) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})",
                (loc_id, item["forecast_date"], item["min_temperature"], item["max_temperature"], item["weather_condition"]),
            )
            forecasts.append(item)
        log_api_request("OpenWeatherMap Forecast", "SUCCESS", f"Retrieved 5-day forecast for {city}")
        return forecasts
    except requests.RequestException as exc:
        log_api_request("OpenWeatherMap Forecast", "ERROR", str(exc))
        raise WeatherAPIError("Failed to retrieve forecast from external API.") from exc
