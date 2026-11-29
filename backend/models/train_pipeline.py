
"""End-to-end training pipeline for telecom anomaly detection."""

import json
from pathlib import Path

from backend.models.anomaly_detection import (
    DEFAULT_CONTAMINATION,
    load_dataset,
    prepare_data,
    train_model,
    predict_anomalies,
)
from backend.models.model_persistence import save_model
from backend.evaluation.ml_evaluation import evaluate_predictions


# Resolve paths relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "telecom_metrics.csv"
MODEL_PATH = PROJECT_ROOT / "artifacts" / "isolation_forest.joblib"
METRICS_PATH = PROJECT_ROOT / "artifacts" / "evaluation_metrics.json"


def run_training_pipeline(
    data_path=DATA_PATH,
    model_path=MODEL_PATH,
    metrics_path=METRICS_PATH,
    contamination=DEFAULT_CONTAMINATION,
):
    """Train, evaluate, and save an anomaly detection model."""

    print("Step 1: Loading dataset...")
    df = load_dataset(data_path)
    print(f"Dataset loaded: {len(df)} records")

    print("\nStep 2: Preparing data...")
    data = prepare_data(df)

    X_train = data["X_train"]
    X_test = data["X_test"]
    y_test = data["y_test"]

    print(f"Training records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")

    print("\nStep 3: Training Isolation Forest...")
    model = train_model(
        X_train,
        contamination=contamination,
    )

    print("\nStep 4: Generating predictions...")
    predictions = predict_anomalies(model, X_test)

    print("\nStep 5: Evaluating model...")
    evaluation = evaluate_predictions(y_test, predictions)

    metrics = {
        "contamination": contamination,
        "total_samples": evaluation["total_samples"],
        "actual_anomalies": evaluation["actual_anomalies"],
        "predicted_anomalies": evaluation["predicted_anomalies"],
        "precision": evaluation["precision"],
        "recall": evaluation["recall"],
        "f1_score": evaluation["f1_score"],
        "true_negatives": evaluation["true_negatives"],
        "false_positives": evaluation["false_positives"],
        "false_negatives": evaluation["false_negatives"],
        "true_positives": evaluation["true_positives"],
    }

    print("\nEvaluation results:")
    print(json.dumps(metrics, indent=4))

    print("\nStep 6: Saving model...")
    save_model(model, model_path)

    print("\nStep 7: Saving evaluation metrics...")
    metrics_path = Path(metrics_path)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    with open(metrics_path, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    print(f"Metrics saved to: {metrics_path}")

    print("\nTraining pipeline completed successfully!")

    return {
        "model": model,
        "metrics": metrics,
        "predictions": predictions,
    }


if __name__ == "__main__":
    run_training_pipeline()
