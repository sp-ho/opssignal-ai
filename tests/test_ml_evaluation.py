
import numpy as np
import pandas as pd
import pytest

from backend.evaluation.ml_evaluation import (
    evaluate_predictions,
    compare_contamination,
)


def test_evaluate_predictions():
    y_true = [0, 0, 0, 1, 1]
    y_pred = [0, 0, 1, 1, 1]

    result = evaluate_predictions(y_true, y_pred)

    assert result["true_negatives"] == 2
    assert result["false_positives"] == 1
    assert result["false_negatives"] == 0
    assert result["true_positives"] == 2

    assert result["precision"] == pytest.approx(2 / 3)
    assert result["recall"] == pytest.approx(1.0)
    assert result["f1_score"] == pytest.approx(0.8)


def test_evaluate_predictions_with_no_incidents():
    y_true = [0, 0, 0]
    y_pred = [0, 0, 0]

    result = evaluate_predictions(y_true, y_pred)

    assert result["precision"] == 0.0
    assert result["recall"] == 0.0
    assert result["f1_score"] == 0.0


def test_confusion_matrix_shape():
    y_true = [0, 0, 1, 1]
    y_pred = [0, 1, 0, 1]

    result = evaluate_predictions(y_true, y_pred)

    assert result["confusion_matrix"].shape == (2, 2)


def test_compare_contamination():
    X_train = pd.DataFrame({
        "feature_1": np.arange(100),
        "feature_2": np.arange(100) * 2,
    })

    X_test = pd.DataFrame({
        "feature_1": np.arange(100, 120),
        "feature_2": np.arange(100, 120) * 2,
    })

    y_test = pd.Series([0] * 18 + [1] * 2)

    results = compare_contamination(
        X_train,
        X_test,
        y_test,
        contamination_values=[0.01, 0.02],
    )

    assert len(results) == 2
    assert list(results.columns) == [
        "Contamination",
        "Predicted anomalies",
        "Precision",
        "Recall",
        "F1-score",
    ]
