
"""Save and load trained machine learning models."""

import joblib
from pathlib import Path


def save_model(model, file_path):
    """Save a trained model to disk."""
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, file_path)
    print(f"Model saved to: {file_path}")


def load_model(file_path):
    """Load a previously saved model."""
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Model file not found: {file_path}"
        )

    return joblib.load(file_path)
