# This program will:
# 1. Generate hourly timestamps for 30 days.
# 2. Generate normal traffic patterns.
# 3. Simulate network metrics based on traffic.
# 4. Inject several known incidents.
# 5. Label the incidents.
# 6. Save the dataset as CSV.


import numpy as np
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

RANDOM_SEED = 42
DAYS = 30

rng = np.random.default_rng(RANDOM_SEED)

START_DATE = "2026-10-01"

SITES = {
    "SITE_A": {
        "base_traffic": 500,
        "capacity": 1200,
        "base_latency": 18,
    },
    "SITE_B": {
        "base_traffic": 300,
        "capacity": 900,
        "base_latency": 22,
    },
    "SITE_C": {
        "base_traffic": 650,
        "capacity": 1500,
        "base_latency": 16,
    },
}


# --------------------------------------------------
# 2. Define synthetic incidents
# --------------------------------------------------

# Day numbers are zero-based.
# Each incident has a starting hour and duration.

INCIDENTS = [
    {
        "site_id": "SITE_A",
        "day": 8,
        "hour": 17,
        "duration": 4,
        "type": "congestion",
    },
    {
        "site_id": "SITE_A",
        "day": 16,
        "hour": 10,
        "duration": 3,
        "type": "packet_loss",
    },
    {
        "site_id": "SITE_B",
        "day": 12,
        "hour": 18,
        "duration": 4,
        "type": "resource_exhaustion",
    },
    {
        "site_id": "SITE_B",
        "day": 22,
        "hour": 9,
        "duration": 3,
        "type": "latency_degradation",
    },
    {
        "site_id": "SITE_C",
        "day": 5,
        "hour": 19,
        "duration": 4,
        "type": "congestion",
    },
    {
        "site_id": "SITE_C",
        "day": 25,
        "hour": 14,
        "duration": 3,
        "type": "packet_loss",
    },
]


# --------------------------------------------------
# 3. Generate hourly timestamps
# --------------------------------------------------

timestamps = pd.date_range(
    start=START_DATE,
    periods=DAYS * 24,
    freq="h",
)


# --------------------------------------------------
# 4. Generate normal network behavior
# --------------------------------------------------

def generate_normal_metrics(timestamp, config):

    hour = timestamp.hour
    weekday = timestamp.day_of_week

    # Morning and evening demand peaks.
    morning_peak = 0.20 * np.exp(
        -((hour - 9) / 3) ** 2
    )

    evening_peak = 0.45 * np.exp(
        -((hour - 20) / 4) ** 2
    )

    daily_factor = (
        0.55 + morning_peak + evening_peak
    )

    # Slightly different demand on weekends.
    weekly_factor = 0.85 if weekday >= 5 else 1.0

    traffic = (
        config["base_traffic"]
        * daily_factor
        * weekly_factor
        * rng.normal(1.0, 0.04)
    )

    traffic = max(traffic, 10)

    # Simulate active connections.
    connections = (
        traffic * 2.5
        + rng.normal(0, 40)
    )

    # CPU generally increases with traffic.
    load_ratio = traffic / config["capacity"]

    cpu = (
        20
        + load_ratio * 55
        + rng.normal(0, 3)
    )

    # Latency generally increases with network load.
    latency = (
        config["base_latency"]
        + load_ratio * 18
        + rng.normal(0, 2)
    )

    # Normal packet loss should remain relatively low.
    packet_loss = max(
        0,
        0.05 + load_ratio * 0.08
        + rng.normal(0, 0.025)
    )

    return {
        "traffic_mbps": traffic,
        "latency_ms": latency,
        "packet_loss_pct": packet_loss,
        "cpu_utilization_pct": cpu,
        "active_connections": connections,
    }


# --------------------------------------------------
# 5. Apply synthetic incident effects
# --------------------------------------------------

def apply_incident(metrics, incident_type):

    if incident_type == "congestion":

        metrics["traffic_mbps"] *= 1.5
        metrics["latency_ms"] += 65
        metrics["cpu_utilization_pct"] += 18
        metrics["packet_loss_pct"] += 1.5
        metrics["active_connections"] *= 1.3

    elif incident_type == "packet_loss":

        metrics["packet_loss_pct"] += 4.0

    elif incident_type == "resource_exhaustion":

        metrics["cpu_utilization_pct"] += 40
        metrics["latency_ms"] += 25

    elif incident_type == "latency_degradation":

        metrics["latency_ms"] += 60


# --------------------------------------------------
# 6. Build the complete dataset
# --------------------------------------------------

records = []

for site_id, config in SITES.items():

    for timestamp in timestamps:

        metrics = generate_normal_metrics(
            timestamp,
            config,
        )

        incident_type = "normal"

        # Check whether an incident is active.
        day_number = (
            timestamp.date()
            - pd.Timestamp(START_DATE).date()
        ).days

        for incident in INCIDENTS:

            if (
                incident["site_id"] == site_id
                and incident["day"] == day_number
                and incident["hour"]
                <= timestamp.hour
                < incident["hour"] + incident["duration"]
            ):

                incident_type = incident["type"]

                apply_incident(
                    metrics,
                    incident_type,
                )

                break

        # Keep metrics within sensible boundaries.
        metrics["cpu_utilization_pct"] = np.clip(
            metrics["cpu_utilization_pct"],
            0,
            100,
        )

        metrics["packet_loss_pct"] = np.clip(
            metrics["packet_loss_pct"],
            0,
            100,
        )

        records.append({
            "timestamp": timestamp,
            "site_id": site_id,
            **metrics,
            "incident_type": incident_type,
            "is_incident": incident_type != "normal",
        })


# --------------------------------------------------
# 7. Create DataFrame and save CSV
# --------------------------------------------------

df = pd.DataFrame(records)

df = df.sort_values(
    ["site_id", "timestamp"]
).reset_index(drop=True)

output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "telecom_metrics.csv"

df.to_csv(output_file, index=False)


# --------------------------------------------------
# 8. Print dataset summary
# --------------------------------------------------

print("\nDataset generated successfully!")

print(f"\nTotal records: {len(df)}")

print(f"Total sites: {df['site_id'].nunique()}")

print(f"Date range: {df['timestamp'].min()} to "
      f"{df['timestamp'].max()}")

print("\nIncident distribution:")

print(df["incident_type"].value_counts())

print("\nDataset preview:")

print(df.head(10).to_string(index=False))

print(f"\nSaved to: {output_file}")
