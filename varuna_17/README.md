# Real-time Groundwater Resource Evaluation using DWLR Data

A complete working software project for monitoring groundwater conditions with simulated DWLR (Digital Water Level Recorder) sensor data. The backend is built with Flask, the frontend uses HTML/CSS/JavaScript, and the dashboard provides live updates, trend charts, groundwater status, and low-level alerts.

## Project Structure

```text
varuna_17/
|-- backend/
|   |-- app.py
|   |-- config.py
|   |-- requirements.txt
|   |-- data/
|   |   `-- groundwater_data.csv
|   `-- services/
|       |-- __init__.py
|       |-- analysis.py
|       `-- dwlr_service.py
|-- frontend/
|   |-- index.html
|   `-- assets/
|       |-- app.js
|       `-- style.css
`-- README.md
```

## Features

- Simulated DWLR sensor data generation and continuous appending of new readings
- Data collection pipeline backed by a CSV dataset
- Data processing and groundwater level analysis
- Status classification: `Safe`, `Warning`, and `Critical`
- Alert system for low groundwater level and recharge/extraction imbalance
- Real-time dashboard updates with line and bar charts
- Recent readings table and aquifer health summary

## Run The Project

1. Open a terminal in the project root.
2. Create and activate a virtual environment if needed.
3. Install the backend dependencies:

```bash
pip install -r backend/requirements.txt
```

4. Start the project:

```bash
python run.py
```

5. Open `http://127.0.0.1:5000/`.

Flask now serves both the backend API and the frontend dashboard from the same process, so no separate frontend server is needed.

## API Endpoints

- `GET /api/health` - service health check
- `GET /api/dashboard` - full dashboard payload including analysis and charts
- `GET /api/readings` - recent readings
- `GET /api/alerts` - current alerts and status
- `POST /api/simulate` - generate a new simulated reading

## Dataset

Sample DWLR data is included in `backend/data/groundwater_data.csv`. If the file is missing, the backend automatically generates a larger seed dataset on startup.

## Notes

- Groundwater levels are simulated in meters.
- Recharge and extraction are simulated in millimeters.
- Thresholds can be adjusted in `backend/config.py`.
