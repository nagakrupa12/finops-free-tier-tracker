import os
import sqlite3
import argparse
from datetime import datetime, timedelta, timezone
import boto3
from dotenv import load_dotenv

# Load AWS credentials from .env if present
load_dotenv()

DB_PATH = "finops_usage.db"

# Define AWS Free Tier Monthly Limits (Customize as needed)
FREE_TIER_LIMITS = {
    "Amazon Elastic Compute Cloud - Compute": {"limit": 750.0, "unit": "Hrs"},
    "Amazon Simple Storage Service": {"limit": 5.0, "unit": "GB"},
    "AWS Lambda": {"limit": 1000000.0, "unit": "Requests"},
    "Amazon Relational Database Service": {"limit": 750.0, "unit": "Hrs"},
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT,
            service_name TEXT,
            usage_quantity REAL,
            unit TEXT,
            estimated_cost REAL,
            free_tier_limit REAL,
            utilization_pct REAL,
            risk_status TEXT
        )
    """)
    conn.commit()
    return conn

def evaluate_risk(usage, limit):
    if limit <= 0:
        return 0.0, "UNTRACKED"
    pct = round((usage / limit) * 100, 2)
    if pct >= 100.0:
        status = "BREACHED"
    elif pct >= 80.0:
        status = "AT_RISK"
    elif pct >= 50.0:
        status = "WARNING"
    else:
        status = "SAFE"
    return pct, status

def fetch_aws_data():
    client = boto3.client("ce", region_name="us-east-1")
    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=7)

    response = client.get_cost_and_usage(
        TimePeriod={"Start": str(start_date), "End": str(end_date)},
        Granularity="DAILY",
        Metrics=["UnblendedCost", "UsageQuantity"],
        GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}]
    )

    records = []
    for day in response["ResultsByTime"]:
        date_str = day["TimePeriod"]["Start"]
        for group in day["Groups"]:
            service = group["Keys"][0]
            cost = float(group["Metrics"]["UnblendedCost"]["Amount"])
            usage = float(group["Metrics"]["UsageQuantity"]["Amount"])
            unit = group["Metrics"]["UsageQuantity"]["Unit"]
            records.append((date_str, service, usage, unit, cost))
    return records

def get_mock_data():
    today = datetime.now(timezone.utc).date()
    sample = []
    for i in range(7):
        d = str(today - timedelta(days=i))
        sample.extend([
            (d, "Amazon Elastic Compute Cloud - Compute", 640.0 - (i * 20), "Hrs", 0.0),
            (d, "Amazon Simple Storage Service", 4.6 - (i * 0.1), "GB", 0.0),
            (d, "AWS Lambda", 250000.0, "Requests", 0.0),
            (d, "Amazon Relational Database Service", 760.0, "Hrs", 0.45),
        ])
    return sample

def save_and_report(records):
    conn = init_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usage_metrics")  # Refresh rolling window

    for date_str, service, usage, unit, cost in records:
        limit_info = FREE_TIER_LIMITS.get(service, {"limit": 0.0, "unit": unit})
        pct, status = evaluate_risk(usage, limit_info["limit"])
        cursor.execute("""
            INSERT INTO usage_metrics 
            (record_date, service_name, usage_quantity, unit, estimated_cost, free_tier_limit, utilization_pct, risk_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (date_str, service, usage, unit, cost, limit_info["limit"], pct, status))

    conn.commit()
    generate_weekly_report(cursor)
    conn.close()

def generate_weekly_report(cursor):
    cursor.execute("""
        SELECT service_name, MAX(usage_quantity), unit, free_tier_limit, MAX(utilization_pct), risk_status, SUM(estimated_cost)
        FROM usage_metrics
        GROUP BY service_name
        ORDER BY utilization_pct DESC
    """)
    rows = cursor.fetchall()

    report_lines = [
        "# Weekly Cloud Free Tier Usage Report\n",
        f"**Generated on:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n",
        "| Service | Peak Usage | Free Tier Limit | Utilization | Status | 7-Day Est. Cost |\n",
        "|---|---|---|---|---|---|\n"
    ]
    for r in rows:
        report_lines.append(f"| {r[0]} | {r[1]:.2f} {r[2]} | {r[3]:.2f} {r[2]} | {r[4]}% | **{r[5]}** | ${r[6]:.2f} |\n")

    os.makedirs("reports", exist_ok=True)
    with open("reports/weekly_usage_report.md", "w", encoding="utf-8") as f:
        f.writelines(report_lines)
    print("Database updated and reports/weekly_usage_report.md generated.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="Use simulated usage data without calling AWS API")
    args = parser.parse_args()

    data = get_mock_data() if args.mock else fetch_aws_data()
    save_and_report(data)
