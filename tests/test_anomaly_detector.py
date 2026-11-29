
import pandas as pd
import pytest

from backend.models.anomaly_detection import (
    prepare_data,
    train_model,
    predict_anomalies,
    run_anomaly_detection,
    FEATURES,
)


@pytest.fixture
def sample_data():
    """Create a small synthetic telecom dataset."""

    return pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-01-01",
            periods=100,
            freq="5min",
        ),
        "traffic_mbps": [100.0] * 100,
        "latency_ms": [20.0] * 100,
        "packet_loss_pct": [0.1] * 100,
        "cpu_utilization_pct": [35.0] * 100,
        "active_connections": [500] * 100,
        "is_incident": [0] * 95 + [1] * 5,
    })


def test_prepare_data(sample_data):
    data = prepare_data(sample_data)

    assert len(data["X_train"]) == 80
    assert len(data["X_test"]) == 20

    assert list(data["X_train"].columns) == FEATURES

    assert data["y_test"].sum() == 5


def test_prepare_data_rejects_invalid_test_size(sample_data):
    with pytest.raises(ValueError):
        prepare_data(sample_data, test_size=1.0)


def test_train_model(sample_data):
    data = prepare_data(sample_data)

    model = train_model(data["X_train"])

    assert model is not None
    assert model.n_estimators == 100


def test_predict_anomalies(sample_data):
    data = prepare_data(sample_data)

    model = train_model(data["X_train"])

    predictions = predict_anomalies(
        model,
        data["X_test"],
    )

    assert len(predictions) == 20
    assert predictions.isin([0, 1]).all()


def test_run_anomaly_detection(sample_data):
    output = run_anomaly_detection(
        sample_data,
        contamination=0.02,
    )

    assert "model" in output
    assert "data" in output
    assert "results" in output

    assert len(output["results"]) == 20
    assert "predicted_anomaly" in output["results"]
    assert "actual_incident" in output["results"]
