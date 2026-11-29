
"""Evaluation utilities for machine learning models."""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
)

from backend.models.anomaly_detection import train_model, predict_anomalies


def evaluate_predictions(y_true, y_pred):
    """
    Evaluate binary anomaly detection predictions.

    Labels:
        0 = Normal
        1 = Incident / Anomaly
    """

    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1],
    )

    tn, fp, fn, tp = cm.ravel()

    report = classification_report(
        y_true,
        y_pred,
        labels=[0, 1],
        target_names=["Normal", "Incident"],
        output_dict=True,
        zero_division=0,
    )

    return {
        "total_samples": len(y_true),
        "actual_anomalies": int(sum(y_true)),
        "predicted_anomalies": int(sum(y_pred)),

        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_positives": int(tp),

        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),

        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),

        "f1_score": f1_score(
            y_true, y_pred, zero_division=0
        ),

        "confusion_matrix": cm,
        "classification_report": report,
    }


def compare_contamination(
    X_train,
    X_test,
    y_test,
    contamination_values=(0.01, 0.02, 0.05),
):
    """Compare Isolation Forest contamination configurations."""

    results = []

    for contamination in contamination_values:

        model = train_model(
            X_train,
            contamination=contamination,
        )

        predictions = predict_anomalies(
            model,
            X_test,
        )

        evaluation = evaluate_predictions(
            y_test,
            predictions,
        )

        results.append({
            "Contamination": contamination,
            "Predicted anomalies": evaluation["predicted_anomalies"],
            "Precision": round(evaluation["precision"], 2),
            "Recall": round(evaluation["recall"], 2),
            "F1-score": round(evaluation["f1_score"], 2),
        })

    return pd.DataFrame(results)


def plot_confusion_matrix(cm, save_path=None):
    """Visualize the confusion matrix."""

    plt.figure(figsize=(6, 5))

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Normal", "Incident"],
        yticklabels=["Normal", "Incident"],
    )

    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.title("Isolation Forest - Confusion Matrix")

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")

    plt.show()
