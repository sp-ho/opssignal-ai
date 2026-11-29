
"""Isolation Forest anomaly detection for telecom network metrics."""

import pandas as pd

from sklearn.ensemble import IsolationForest


# Network KPI features used by the anomaly detection model.
FEATURES = [
    "traffic_mbps",
    "latency_ms",
    "packet_loss_pct",
    "cpu_utilization_pct",
    "active_connections",
]

DEFAULT_CONTAMINATION = 0.02
DEFAULT_TEST_SIZE = 0.20
DEFAULT_RANDOM_STATE = 42
DEFAULT_N_ESTIMATORS = 100


def load_dataset(file_path):
    """Load telecom metrics and parse timestamps."""

    df = pd.read_csv(
        file_path,
        parse_dates=["timestamp"]
    )

    return df


def prepare_data(df, test_size=DEFAULT_TEST_SIZE):
    """
    Prepare features and labels.

    Sort observations chronologically and use the first portion
    for training and the remaining portion for testing.
    """

    required_columns = FEATURES + ["timestamp", "is_incident"]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1.")

    df = df.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="raise"
    )

    df = df.sort_values("timestamp").reset_index(drop=True)

    if df[FEATURES].isnull().any().any():
        raise ValueError("Feature data contains missing values.")

    if not df[FEATURES].select_dtypes(
        include="number"
    ).columns.equals(pd.Index(FEATURES)):
        raise ValueError("All model features must be numeric.")

    if df["is_incident"].isnull().any():
        raise ValueError("Incident labels contain missing values.")

    if not df["is_incident"].isin([0, 1]).all():
        raise ValueError("Incident labels must contain only 0 or 1.")

    X = df[FEATURES].copy()
    y = df["is_incident"].astype(int)

    split_point = int(len(df) * (1 - test_size))

    if split_point == 0 or split_point == len(df):
        raise ValueError("Insufficient observations for data splitting.")

    X_train = X.iloc[:split_point].copy()
    X_test = X.iloc[split_point:].copy()

    y_train = y.iloc[:split_point].copy()
    y_test = y.iloc[split_point:].copy()

    return {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
    }


def train_model(
    X_train,
    contamination=DEFAULT_CONTAMINATION,
    n_estimators=DEFAULT_N_ESTIMATORS,
    random_state=DEFAULT_RANDOM_STATE,
):
    """Train an Isolation Forest model."""

    if not 0 < contamination <= 0.5:
        raise ValueError("contamination must be in (0, 0.5].")

    model = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=random_state,
    )

    model.fit(X_train)

    return model


def predict_anomalies(model, X_test):
    """
    Generate anomaly predictions.

    Isolation Forest:
        1  = Normal
       -1  = Anomaly

    Application convention:
        0  = Normal
        1  = Anomaly
    """

    predictions = model.predict(X_test)

    predicted_anomalies = (predictions == -1).astype(int)

    return pd.Series(
        predicted_anomalies,
        index=X_test.index,
        name="predicted_anomaly",
    )


def run_anomaly_detection(
    df,
    contamination=DEFAULT_CONTAMINATION,
    test_size=DEFAULT_TEST_SIZE,
):
    """Run the complete anomaly detection workflow."""

    data = prepare_data(df, test_size=test_size)

    model = train_model(
        data["X_train"],
        contamination=contamination,
    )

    predictions = predict_anomalies(
        model,
        data["X_test"],
    )

    results = data["X_test"].copy()

    results["actual_incident"] = data["y_test"]
    results["predicted_anomaly"] = predictions

    return {
        "model": model,
        "data": data,
        "results": results,
    }
