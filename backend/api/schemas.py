
"""Request and response schemas for OpsSignal AI."""

from pydantic import BaseModel, Field
from typing import List

class TelecomMetrics(BaseModel):
    traffic_mbps: float = Field(ge=0)
    latency_ms: float = Field(ge=0)
    packet_loss_pct: float = Field(ge=0, le=100)
    cpu_utilization_pct: float = Field(ge=0, le=100)
    active_connections: float = Field(ge=0)


class PredictionResponse(BaseModel):
    predicted_anomaly: int
    status: str


class BatchPredictionRequest(BaseModel):
    records: List[TelecomMetrics] = Field(
        min_length=1,
        max_length=1000,
    )


class BatchPredictionResponse(BaseModel):
    total_records: int
    total_anomalies: int
    total_normal: int
    predictions: List[PredictionResponse]
