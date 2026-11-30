"""FastAPI application for OpsSignal AI."""

import pandas as pd
import logging

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.api.schemas import (
    TelecomMetrics,
    PredictionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse,
)
from backend.models.anomaly_detection import predict_anomalies
from backend.models.model_persistence import load_model
from backend.agent.incident_agent import incident_agent

logger = logging.getLogger(__name__)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "artifacts" / "isolation_forest.joblib"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the trained model once when the API starts."""

    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"Model artifact not found: {MODEL_PATH}. "
            "Run the training pipeline first."
        )

    app.state.model = load_model(MODEL_PATH)
    print("OpsSignal AI model loaded successfully.")

    yield

    print("OpsSignal AI shutting down.")


app = FastAPI(
    title="OpsSignal AI",
    description="Telecom network anomaly detection API",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post(
    "/api/v1/predict",
    response_model=PredictionResponse,
)
def predict(metrics: TelecomMetrics):

    model = app.state.model

    # Keep feature order consistent with model training.
    input_data = pd.DataFrame([metrics.model_dump()])

    try:
        prediction = predict_anomalies(
            model,
            input_data,
        )

        is_anomaly = int(prediction.iloc[0])

        return PredictionResponse(
            predicted_anomaly=is_anomaly,
            status=(
                "Anomaly detected"
                if is_anomaly == 1
                else "Normal"
            ),
        )

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Prediction failed: {exc}",
        ) from exc


@app.post(
    "/api/v1/predict/batch",
    response_model=BatchPredictionResponse,
)
def predict_batch(request: BatchPredictionRequest):

    model = app.state.model

    # Convert all records into a single DataFrame.
    input_data = pd.DataFrame([
        record.model_dump()
        for record in request.records
    ])

    try:
        predictions = predict_anomalies(
            model,
            input_data,
        )

        results = [
            PredictionResponse(
                predicted_anomaly=int(prediction),
                status=(
                    "Anomaly detected"
                    if prediction == 1
                    else "Normal"
                ),
            )
            for prediction in predictions
        ]

        total_anomalies = sum(
            result.predicted_anomaly for result in results
        )

        total_records = len(results)

        return BatchPredictionResponse(
            total_records=total_records,
            total_anomalies=total_anomalies,
            total_normal=total_records - total_anomalies,
            predictions=results,
        )

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Batch prediction failed: {exc}",
        ) from exc

@app.post("/api/v1/analyze-incident")
def analyze_incident(metrics: TelecomMetrics):

    model = app.state.model

    # Step 1: Convert the submitted metrics into a DataFrame.
    input_data = pd.DataFrame([metrics.model_dump()])

    try:
        # Step 2: Run the Isolation Forest model.
        prediction = predict_anomalies(
            model,
            input_data,
        )

        is_anomaly = bool(prediction.iloc[0])

        # Step 3: Prepare the input state for LangGraph.
        agent_state = {
            "metrics": metrics.model_dump(),
            "anomaly_detected": is_anomaly,
            "incident_analysis": "",
        }

        # Step 4: Invoke the AI incident analysis agent.
        result = incident_agent.invoke(agent_state)

        # Step 5: Return the combined result.
        return {
            "predicted_anomaly": int(is_anomaly),
            "status": (
                "Anomaly detected"
                if is_anomaly
                else "Normal"
            ),
            "incident_analysis": result["incident_analysis"],
        }

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Incident analysis failed: {exc}",
        ) from exc

    except Exception as exc:
        logger.exception("AI incident analysis failed")

        raise HTTPException(
            status_code=502,
            detail="AI incident analysis service failed. Check the Vertex AI connection and application logs."
        ) from exc