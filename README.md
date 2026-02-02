# F1 Pit Wall Telemetry

A hybrid application to monitor high-performance race car telemetry.

## Components
1.  **Backend**: Django + DRF (API, Race Data Analysis)
2.  **Web Frontend**: React + Recharts (Live Telemetry Dashboard)
3.  **Desktop App**: PyQt5 (Pit Wall Station, Engine Mapping)

## Setup & Running

### Prerequisites
- Python 3.8+
- Node.js & npm

### 1. Backend
```bash
cd backend
python manage.py runserver
```

### 2. Web Frontend
```bash
cd web-frontend
npm install
npm run dev
```
Access at `http://localhost:5173`.

### 3. Desktop App
```bash
cd desktop-app
pip install -r requirements.txt
python pit_wall_desktop.py
```

## Features
- **Upload**: Ingest `f1_race_log.csv` (Speed, RPM, Lateral G).
- **Analysis**: Detects **Redline** incidents (>13k RPM) and **Traction Loss** (>5G).
- **Visualization**: React Dashboard shows Speed Traces. Desktop App shows RPM/Speed Heatmaps.
- **Export**: PDF Race Reports.
