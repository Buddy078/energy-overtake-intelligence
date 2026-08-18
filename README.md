# Energy & Overtake Intelligence

An explainable AI-powered Formula 1 race strategy system that recommends whether a driver should attack, defend, save energy, manage tyres, pit, or hold position.

The system combines race-state inputs, tyre condition, ERS energy, fuel margin, weather, track characteristics, pit strategy, historical FastF1 data, and FIA 2026 race-control constraints.

> This is an educational strategy-support project. It does not reproduce proprietary F1 team telemetry, private fuel data, battery state, power-unit health data, or official FIA steward decisions.

---

## Features

### Strategy recommendations

The engine can recommend:

- `PREPARE_OVERTAKE`
- `DEFEND_NORMAL`
- `SAVE_ENERGY`
- `FUEL_SAVE`
- `MANAGE_TYRES_AND_ENERGY`
- `PIT_NOW`
- `PIT_OR_MANAGE_TYRES`
- `HOLD_POSITION`

### FIA race-control safeguards

The system restricts ordinary attack recommendations during:

- Red flag conditions
- Safety Car conditions
- Virtual Safety Car conditions
- Yellow-flag conditions

### Strategy inputs

The engine considers:

- Driver position
- Car ahead and car behind
- Gap to car ahead and behind
- Tyre compound
- Tyre age
- Tyre grip estimate
- Tyre cliff-risk estimate
- ERS state of charge
- Energy reserve for defence
- Fuel remaining
- Fuel margin
- Track temperature
- Air temperature
- Rain probability
- Track condition
- Number of slow and fast corners
- Pit stops completed
- Estimated pit-lane time loss
- Power-unit age estimate
- Reliability-risk estimate
- FIA race-control state

### Historical FastF1 data mode

The application can load historical race context for the:

```text
2023 Italian Grand Prix — Monza Race
```

Historical data includes:

- Driver and lap selection
- Race position
- Tyre compound
- Tyre life
- Stint context
- Pit-stop history
- Weather context
- Track temperature
- Air temperature
- Rainfall context

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | FastAPI, Pydantic |
| Database | SQLite, SQLAlchemy |
| Data processing | Python, Pandas, NumPy |
| Historical F1 data | FastF1 |
| Strategy engine | Rule-based Python decision engine |
| API testing | Swagger UI / OpenAPI |

---

## Project architecture

```text
React Dashboard
      |
      | HTTP requests
      v
FastAPI Backend
      |
      ├── FIA 2026 rule layer
      ├── Strategy engine
      ├── Tyre service
      ├── Energy and fuel service
      ├── Pit strategy service
      ├── Historical FastF1 adapter
      |
      v
SQLite Database
      |
      ├── Race snapshots
      └── Strategy recommendations
```

---

## Current capabilities

### Simulation mode

Simulation mode lets users alter race scenarios from the dashboard:

- Toggle Safety Car
- Set ERS to strong or low
- Set fuel margin to safe or critical
- Set tyre state to fresh or cliff-risk
- Request a new strategy recommendation

### Historical mode

Historical mode allows users to:

1. Select a driver.
2. Select a lap.
3. Load historical Monza 2023 race context.
4. Generate a recommendation from the adapted race snapshot.

Available initial driver selections include:

```text
VER — Max Verstappen
SAI — Carlos Sainz
LEC — Charles Leclerc
NOR — Lando Norris
PER — Sergio Perez
HAM — Lewis Hamilton
```

---

## Project structure

```text
energy-overtake-intelligence/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── historical.py
│   │   │   └── strategy.py
│   │   ├── models/
│   │   │   ├── database.py
│   │   │   └── race.py
│   │   ├── rules/
│   │   │   └── fia_2026.py
│   │   ├── services/
│   │   │   ├── energy_service.py
│   │   │   ├── fastf1_adapter.py
│   │   │   ├── pit_service.py
│   │   │   ├── strategy_engine.py
│   │   │   └── tyre_service.py
│   │   ├── database.py
│   │   └── main.py
│   ├── data/
│   │   ├── exports/
│   │   └── fastf1_cache/
│   ├── scripts/
│   │   └── export_monza_2023.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── docs/
├── notebooks/
├── .gitignore
└── README.md
```

---

## Installation

### Prerequisites

Install:

- Python 3.10 or later
- Node.js 18 or later
- Git

### Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/energy-overtake-intelligence.git
cd energy-overtake-intelligence
```

### Backend setup

```bash
cd backend
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start FastAPI:

```bash
python -m uvicorn app.main:app --reload
```

Backend URLs:

```text
API: http://127.0.0.1:8000
Swagger documentation: http://127.0.0.1:8000/docs
Health endpoint: http://127.0.0.1:8000/health
```

### Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173/
```

---

## FastF1 historical data setup

Before using historical mode, export the Monza 2023 race data.

From the `backend` folder:

```bash
python scripts/export_monza_2023.py
```

This creates local data exports:

```text
backend/data/exports/monza_2023_race_laps.csv
backend/data/exports/monza_2023_race_weather.csv
backend/data/exports/monza_2023_race_results.csv
```

The FastF1 cache and exported data are excluded from Git because they are generated locally.

---

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check whether the backend is running |
| `POST` | `/api/v1/strategy/recommend` | Generate a strategy recommendation from a race snapshot |
| `GET` | `/api/v1/strategy/history` | Retrieve saved recommendation history |
| `GET` | `/api/v1/historical/monza-2023/recommendation` | Generate a recommendation from historical Monza 2023 data |

### Historical API example

```text
GET /api/v1/historical/monza-2023/recommendation?driver=VER&lap=30
```

Example response structure:

```json
{
  "source": {
    "event": "2023 Italian Grand Prix",
    "session": "Race",
    "driver": "VER",
    "lap": 30,
    "data_type": "Historical FastF1 lap and weather data"
  },
  "snapshot": {},
  "recommendation": {}
}
```

---

## Recommendation logic

The decision engine uses a priority order:

```text
1. FIA race-control restriction
2. Critical fuel condition
3. Critical ERS condition
4. Mandatory pit decision due to tyre cliff
5. Overtake opportunity
6. Defensive pressure
7. Tyre and energy management
```

### Example strategy response

```json
{
  "recommendation": "PREPARE_OVERTAKE",
  "confidence": 0.81,
  "overtake_probability": 0.89,
  "defence_priority": "LOW",
  "penalty_risk": "LOW",
  "rule_status": "PERMITTED",
  "energy_plan": {
    "recommended_deployment_mj": 1.5,
    "minimum_reserve_mj": 1.3
  }
}
```

---

## FIA 2026 compliance model

The current FIA rule layer includes basic race-control logic for:

- Red flags
- Safety Cars
- Virtual Safety Cars
- Yellow flags

The engine prioritizes these safety constraints over performance recommendations.

Example:

```text
Safety Car active
→ HOLD_POSITION
→ Rule status: RESTRICTED
→ Normal attack recommendation blocked
```

The official FIA 2026 regulations should remain the source of truth. Future versions will map individual rules to the current FIA Sporting and Technical regulation articles.

---

## Important limitations

This application uses public historical data and transparent engineering estimates.

The following values are currently estimated because they are not publicly available at team-level precision:

- Live ERS state of charge
- Energy harvesting and deployment
- Exact fuel load and fuel margin
- Private power-unit health
- Engine efficiency loss
- Exact front and rear gaps for all historical contexts
- Dirty-air aerodynamic loss
- Driver intent and aggression
- FIA steward penalty outcome

The engine should be treated as an explainable educational strategy simulator, not an official race-control or team-engineering system.

---

## Planned improvements

- Derive real gaps from historical timing data
- Add track profiles for multiple circuits
- Add dirty-air and clean-air scoring
- Add dynamic tyre degradation prediction
- Add lap-by-lap simulation
- Add Monte Carlo race-strategy simulation
- Add proper FIA article references in the rule layer
- Add unit and integration tests
- Add strategy history charts
- Add real-time session support where public data is available
- Deploy frontend and backend
- Add a stronger penalty-risk model

---

## Demo flow

1. Start FastAPI backend.
2. Start React frontend.
3. Open the dashboard at `http://localhost:5173`.
4. Use simulation controls to test Safety Car, ERS, fuel and tyre scenarios.
5. Click **Get Recommendation**.
6. Select a historical driver and lap.
7. Click **Load Selected Lap**.
8. Explain the recommendation, tyre state, energy state, pit strategy and FIA rule status.

---

## License

This project is intended for educational and hackathon use.

Formula 1, FIA, team names, driver names and circuit references belong to their respective owners.