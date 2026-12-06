# WEATHER DATA MANAGEMENT SYSTEM

An Activity-Based Learning (ABL) Software Engineering project developed at **Vasireddy Venkatadri International Technological University (VVITU)**, Department of Computer Science and Engineering (II Year B.Tech – III Sem, CSE & CSE(AI)).

## Team Members
- **M. Teja Sri** (`2025DAMBT10998`)
- **M. Parvathi Vallabh** (`2025DAMBT10999`)
- **M. Saketh** (`2025DAMBT11000`)
- **M. Sivamani** (`2025DAMBT11001`)
- **M. Vishnu Vardhan** (`2025DAMBT11002`)

**Supervisor:** Dr. Mahammad Firose Shaik, Associate Professor, Dept. of CSE & AI

## Architecture & Tech Stack
- **Presentation Layer:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Application Layer:** Python 3, Flask
- **Data Layer:** MySQL (with local SQLite fallback for quick setup)
- **External API:** OpenWeatherMap API (Current Weather & 5-Day Forecast)

## Repository Structure
```
WEATHER-DATA-MANAGEMENT-SYSTEM/
├── app.py                  # Main Flask application & web routes
├── config.py               # Environment & database configuration
├── db.py                   # MySQL/SQLite database abstraction & seed helper
├── schema.sql              # MySQL relational database schema (5 entities)
├── requirements.txt        # Python dependencies
├── .env.example            # Sample environment variables
├── routes/
│   └── api.py              # REST APIs (/api/weather, /api/forecast, /api/history, /api/logs, /api/reports/export)
├── services/
│   └── weather_api.py      # OpenWeatherMap API integration, validation & logging
├── templates/              # Bootstrap HTML templates
├── static/                 # Custom CSS & interactive JS
├── tests/
│   └── test_app.py         # Unit & integration tests (TC01-TC12)
├── docs/                   # Project Report (.docx)
└── presentation/           # Project Presentation (.pptx)
```

## Quick Start
1. **Create a virtual environment & install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Add your OPENWEATHER_API_KEY and MySQL credentials (or leave DB_ENGINE=sqlite for instant local run)
   ```
3. **Run the application:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.
   - **Demo Admin Login:** `admin@vvitu.ac.in` / `admin123`
   - **Demo User Login:** `user@vvitu.ac.in` / `user123`

## REST API Endpoints
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/weather?city=<name>` | `GET` | Fetch current weather from OpenWeatherMap, validate, store in DB, and log request |
| `/api/forecast?city=<name>` | `GET` | Retrieve and store upcoming forecast records |
| `/api/history?city=<name>` | `GET` | Query historical weather records from the database |
| `/api/locations` | `GET`, `POST` | List or add tracked geographical locations |
| `/api/logs` | `GET` | Retrieve API request & response logs (Admin only) |
| `/api/reports/export` | `GET` | Export stored weather records as CSV |
