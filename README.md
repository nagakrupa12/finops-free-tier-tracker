# AWS FinOps Free Tier Usage Tracker & Cloud Cost Visibility Dashboard

A lightweight FinOps monitoring pipeline that tracks AWS Free Tier resource consumption, flags at-risk or breached services before unexpected charges accrue, and visualizes real-time utilization and spend in Grafana.

## Architecture
`AWS Cost Explorer / Usage Metrics` → `Python ETL & Risk Engine` → `SQLite (finops_usage.db)` → `Grafana Dashboard`

## Dashboard Preview
![FinOps Dashboard](screenshots/dashboard.png)

## Key Dashboard Panels
1. **Free Tier Utilization Gauge:** Color-coded bar gauge tracking percentage quota used across Amazon EC2, Amazon S3, AWS Lambda, and Amazon RDS.
2. **At-Risk & Breached Services:** Tabular breakdown showing current usage, Free Tier limit, percentage utilized, risk status (`SAFE`, `WARNING`, `AT_RISK`, `BREACHED`), and estimated cost.
3. **Daily Usage Trend:** Time-series chart tracking daily resource consumption trajectories across services.
4. **Total Estimated Spend:** Stat card highlighting cumulative estimated out-of-tier spend (`$3.15`).

## Project Structure
- `docs/alert_logic.md` — Threshold formulas and Free Tier baselines
- `reports/weekly_usage_report.md` — Generated FinOps summary & optimization report
- `screenshots/dashboard.png` — Grafana dashboard capture
- `scripts/fetch_usage.py` — Usage ingestion, threshold evaluation, and SQLite loader
- `finops_usage.db` — Local SQLite metrics database
- `README.md` — Project overview and setup guide

## Setup & Execution
1. Install dependencies: `pip install boto3`
2. Run the ingestion and risk flagging script: `python scripts/fetch_usage.py`
3. Start Grafana (`http://localhost:3000`) with `frser-sqlite-datasource` connected to `finops_usage.db` and open **AWS FinOps Free Tier Tracker**.

## Alert & Risk Thresholds
See [docs/alert_logic.md](docs/alert_logic.md) for the complete utilization formula, status tiers, and AWS Free Tier service baselines.
