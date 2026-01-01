#!/usr/bin/env python3
"""
Sample data ingestion script.
Demonstrates how to ingest logs and alerts into RCA Copilot.
"""
import json
import sys
from pathlib import Path
import requests

# API base URL
API_BASE = "http://localhost:8000"


def load_json_file(filepath):
    """Load JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)


def ingest_logs(logs):
    """Ingest log signals."""
    print(f"Ingesting {len(logs)} logs...")
    response = requests.post(f"{API_BASE}/api/ingest/logs", json=logs)

    if response.status_code == 200:
        print(f"✓ Successfully ingested {response.json()['count']} logs")
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        sys.exit(1)


def ingest_alerts(alerts):
    """Ingest alert signals."""
    print(f"Ingesting {len(alerts)} alerts...")
    response = requests.post(f"{API_BASE}/api/ingest/alerts", json=alerts)

    if response.status_code == 200:
        print(f"✓ Successfully ingested {response.json()['count']} alerts")
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        sys.exit(1)


def main():
    """Main function."""
    print("RCA Copilot - Sample Data Ingestion")
    print("=" * 50)

    # Get script directory
    script_dir = Path(__file__).parent
    payloads_dir = script_dir / "sample_payloads"

    # Check if API is available
    try:
        response = requests.get(f"{API_BASE}/api/health")
        if response.status_code != 200:
            print(f"✗ API is not healthy: {response.status_code}")
            sys.exit(1)
        print("✓ API is healthy")
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to API at {API_BASE}")
        print("  Make sure the backend is running:")
        print("  docker compose up backend")
        sys.exit(1)

    # Load sample data
    logs_file = payloads_dir / "logs.json"
    alerts_file = payloads_dir / "alerts.json"

    if logs_file.exists():
        logs = load_json_file(logs_file)
        ingest_logs(logs)
    else:
        print(f"⚠ Logs file not found: {logs_file}")

    if alerts_file.exists():
        alerts = load_json_file(alerts_file)
        ingest_alerts(alerts)
    else:
        print(f"⚠ Alerts file not found: {alerts_file}")

    print("\n" + "=" * 50)
    print("✓ Sample data ingestion complete!")
    print(f"\nView incidents at: {API_BASE.replace(':8000', ':3000')}/incidents")
    print(f"API docs: {API_BASE}/docs")


if __name__ == "__main__":
    main()
