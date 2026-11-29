
import pandas as pd
import pytest

from backend.models.anomaly_detection import train_model, predict_anomalies
from backend.models.model_persistence import save_model, load_model


def test_save_and_load_model(tmp_path):
    # Create sample training data
    X_train = pd.DataFrame({
        "traffic_mbps": range(100),
        "latency_ms": range(100, 200),
        "packet_loss_pct": [0.1] * 100,
        "cpu_utilization_pct": range(20, 120),
        "active_connections": range(200, 300),
    })

    # Train model
    model = train_model(X_train, contamination=0.02)

    # Save model
    model_path = tmp_path / "models" / "isolation_forest.joblib"
    save_model(model, model_path)

    # Load model
    loaded_model = load_model(model_path)

    # Compare predictions from both models
    original_predictions = predict_anomalies(model, X_train)
    loaded_predictions = predict_anomalies(loaded_model, X_train)

    assert original_predictions.equals(loaded_predictions)


def test_load_missing_model():
    with pytest.raises(FileNotFoundError):
        load_model("models/nonexistent.joblib")
