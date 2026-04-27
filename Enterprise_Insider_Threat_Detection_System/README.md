# Enterprise Insider Threat Detection System

A production-style Python cybersecurity platform for SOC teams. It ingests employee activity, builds per-user behavioral baselines, detects anomalies, assigns weighted insider-threat risk scores, generates alerts, and presents findings in a Tkinter desktop dashboard.

## Features

- Secure password hashing with role-based access concepts for `admin` and `employee`
- CSV/XLSX ingestion plus simulated real-time log generation
- MySQL schema with indexed `users`, `activity_logs`, `anomaly_events`, `risk_scores`, and `audit_reports`
- Pandas preprocessing for missing values, timestamps, working-hours detection, and normalization
- NumPy z-score behavioral analytics per user
- Weighted risk scoring for after-hours access, bulk download, restricted access, USB use, unusual IP, failed logins, and behavioral deviation
- Lightweight anomaly-score model with statistical risk scoring
- Tkinter SOC desktop dashboard with KPI cards, charts, high-risk users, recent alerts, upload, refresh, and report generation
- PIL/OpenCV report generation with graph snapshots

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

You can also launch it with:

```powershell
python -m app
```

On Windows, double-click `start.bat` or run:

```powershell
.\start.bat
```

Default demo login:

- Username: `admin`
- Password: `admin123`

App flow:

1. Sign in on the analyst login screen.
2. Upload a CSV/XLSX activity dataset, or choose the bundled sample dataset.
3. The system validates the file, runs analytics, then opens the dashboard with KPIs, graphs, high-risk users, and alerts.

## Configuration

Copy `.env.example` to `.env` to customize the desktop product without editing source code:

```powershell
Copy-Item .env.example .env
```

Configurable values include:

- `APP_TITLE`, `APP_SHORT_NAME`, `ORGANIZATION_NAME`
- `ADMIN_USERNAME`, `ADMIN_PASSWORD`, or `ADMIN_PASSWORD_HASH`
- `SAMPLE_DATA_PATH`
- `REPORT_OUTPUT_DIR`
- MySQL connection settings

## MySQL Setup

```sql
SOURCE app/database/schema.sql;
```

Copy `.env.example` to `.env` and update the database credentials.

To seed sample activity into MySQL:

```powershell
python scripts/seed_database.py
```

## Run Detection Pipeline

```powershell
python scripts/run_pipeline.py
```

The bundled dataset in `data/sample_activity_logs.csv` is a simplified CERT-style scenario set with normal office behavior and insider-risk events such as bulk downloads, restricted access, USB usage, and unusual IP addresses.

For a larger upload test, use:

- `data/enterprise_activity_logs_large.csv`

This file contains simulated enterprise activity events across 120 users.

## Project Structure

```text
app/
  backend/       application service facade used by the frontend
  frontend/      Tkinter SOC analyst console
  auth/          password hashing, role policy, session model
  database/      MySQL connection pool, repository, schema
  ingestion/     CSV/XLSX loader and real-time simulator
  analytics/     preprocessing, baseline analytics, risk scoring, ML model
  alerts/        real-time alert generation boundary
  dashboard/     compatibility import wrapper
  reports/       PIL/OpenCV security report generation
data/            sample insider-threat dataset
docs/            architecture diagram
scripts/         CLI pipeline and database seeding
tests/           focused unit tests
```

## Architecture

See `docs/architecture.txt` for the text system diagram.

## Notes for Production Hardening

- Replace the demo dashboard login with a persistent user repository and signed server-side sessions.
- Put the analyst workstation behind enterprise SSO, device posture checks, and network controls.
- Store secrets in a managed vault instead of `.env`.
- Add row-level audit trails for analyst acknowledgements and report downloads.
- Add scheduled model retraining and drift monitoring.
