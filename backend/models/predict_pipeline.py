
"""Load a trained model and predict telecom anomalies."""

from pathlib import Path

from backend.models.anomaly_detection import (
    FEATURES,
    load_dataset,
    prepare_data,
    predict_anomalies,
)
from backend.models.model_persistence import load_model


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "telecom_metrics.csv"
MODEL_PATH = PROJECT_ROOT / "artifacts" / "isolation_forest.joblib"


def run_prediction_pipeline(data_path=DATA_PATH, model_path=MODEL_PATH):

    print("Step 1: Loading saved model...")
    model = load_model(model_path)

    print("\nStep 2: Loading telecom data...")
    df = load_dataset(data_path)

    # Use the same chronological split as the training pipeline.
    data = prepare_data(df)

    X_test = data["X_test"]

    print("\nStep 3: Generating predictions...")
    predictions = predict_anomalies(model, X_test)

    results = X_test.copy()
    results["predicted_anomaly"] = predictions

    # Display ground truth for evaluation only.
    results["actual_incident"] = data["y_test"]

    print("\nPrediction summary:")
    print(f"Total records: {len(results)}")
    print(f"Predicted anomalies: {predictions.sum()}")

    print("\nDetected anomalies:")
    print(
        results[results["predicted_anomaly"] == 1]
        .to_string()
    )

    return results


if __name__ == "__main__":
    run_prediction_pipeline()
