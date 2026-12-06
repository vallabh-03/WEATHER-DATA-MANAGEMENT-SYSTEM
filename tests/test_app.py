import os
import tempfile
import pytest

os.environ["DB_ENGINE"] = "sqlite"
os.environ["SQLITE_PATH"] = os.path.join(tempfile.gettempdir(), "test_weather_system.db")

from app import app
from db import init_db


@pytest.fixture
def client():
    if os.path.exists(os.environ["SQLITE_PATH"]):
        os.remove(os.environ["SQLITE_PATH"])
    init_db()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_tc01_home_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Weather Data Management System" in res.data


def test_tc02_tc04_tc05_valid_city_weather_and_forecast(client):
    res = client.get("/api/weather?city=Rajampeta")
    assert res.status_code == 200
    assert res.get_json()["status"] == "success"
    f_res = client.get("/api/forecast?city=Rajampeta")
    assert f_res.status_code == 200
    assert len(f_res.get_json()["forecast"]) == 5


def test_tc03_invalid_city(client):
    res = client.get("/api/weather?city=")
    assert res.status_code == 400


def test_tc09_historical_records(client):
    res = client.get("/api/history?city=Rajampeta")
    assert res.status_code == 200
    assert len(res.get_json()["records"]) >= 1


def test_tc11_unauthorized_admin_access(client):
    res = client.get("/admin", follow_redirects=False)
    assert res.status_code == 302


def test_tc12_export_report(client):
    res = client.get("/api/reports/export")
    assert res.status_code == 200
    assert b"Record ID,City,Country" in res.data
