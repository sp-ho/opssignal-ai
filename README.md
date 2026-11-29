# OpsSignal AI - Intelligent Telecom Network Monitoring & Incident Analysis

OpsSignal AI is an AI-powered telecom network monitoring and incident analysis platform that combines machine learning, agentic AI, and REST APIs to identify unusual network behavior and generate actionable troubleshooting insights.

The project demonstrates an end-to-end applied AI engineering workflow, from synthetic telecom data generation and ML experimentation to model deployment through FastAPI and AI-powered incident analysis using LangGraph and Google Vertex AI.

## Key Features

- **Telecom Data Generation:** Generate synthetic network performance data containing traffic, latency, packet loss, CPU utilization, and active connection metrics.
- **Machine Learning Anomaly Detection:** Use Scikit-learn Isolation Forest to identify unusual network behavior.
- **Model Evaluation:** Evaluate anomaly detection performance using precision, recall, F1-score, and confusion matrices.
- **ML Pipeline:** Separate model training, prediction, evaluation, and model persistence workflows.
- **REST API:** Expose ML predictions through FastAPI with Pydantic request validation.
- **Agentic AI Incident Analysis:** Use LangGraph to orchestrate an AI workflow powered by Gemini on Google Vertex AI.
- **AI-Generated Troubleshooting Insights:** Generate incident summaries, potential technical causes, potential customer impact, and recommended troubleshooting steps.

## System Architecture

```mermaid
flowchart TD
    A["Synthetic Telecom Data"] --> B["Data Exploration & Processing"]
    B --> C["Isolation Forest Model"]
    C --> D["Anomaly Prediction"]
    D --> E["FastAPI REST API"]
    E --> F["LangGraph Incident Analysis Agent"]
    F --> G["Gemini on Vertex AI"]
    G --> H["AI Incident Analysis"]
    H --> I["Prediction & Analysis Response"]
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, Isolation Forest |
| Model Evaluation | Scikit-learn metrics, Matplotlib |
| API Development | FastAPI, Pydantic |
| Agent Orchestration | LangGraph |
| Generative AI | Gemini |
| Cloud AI Platform | Google Cloud Vertex AI |
| Authentication | Google Cloud Application Default Credentials |
| Testing | Pytest |
| Development | Jupyter Notebook, VS Code |
| Containerization | Docker (planned/in progress) |

## Machine Learning Approach

The anomaly detection component uses the Isolation Forest algorithm to identify unusual patterns across five telecom network performance indicators:

- Traffic (Mbps)
- Latency (ms)
- Packet loss (%)
- CPU utilization (%)
- Active connections

The dataset is divided chronologically into training and testing sets to preserve the time ordering of observations.

The model uses the following configuration:

| Parameter | Value |
|---|---:|
| Algorithm | Isolation Forest |
| Number of estimators | 100 |
| Contamination | 0.02 |
| Training split | 80% |
| Testing split | 20% |
| Random state | 42 |

### Initial Model Evaluation

The initial evaluation produced the following results:

| Metric | Result |
|---|---:|
| Test samples | 432 |
| Actual incidents | 3 |
| Predicted anomalies | 6 |
| Precision | 0.50 |
| Recall | 1.00 |
| F1-score | 0.67 |
| Accuracy | 0.9931 |

**Evaluation note:** The initial test set contains only three incident examples. Although all three were detected, this small positive sample is insufficient to establish robust real-world performance. Further work will expand incident scenarios and improve validation.

## AI Incident Analysis

OpsSignal AI integrates a LangGraph workflow with Gemini through Google Vertex AI.

When network metrics are submitted to the incident analysis endpoint:

1. FastAPI validates the incoming metrics.
2. The Isolation Forest model predicts whether the observation is anomalous.
3. LangGraph passes the network metrics and ML prediction to the AI agent.
4. Gemini analyzes the observation and generates a structured report.
5. FastAPI returns the ML prediction and AI-generated analysis.

The AI analysis includes:

- Incident summary
- Potential technical causes
- Potential customer impact
- Recommended troubleshooting steps

The agent is instructed to distinguish observed metrics from hypotheses and avoid claiming a confirmed root cause without supporting evidence.

## REST API Endpoints

The FastAPI application currently exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/predict` | Predict anomaly for a single observation |
| POST | `/api/v1/predict/batch` | Predict anomalies for multiple observations |
| POST | `/api/v1/analyze-incident` | Run ML prediction and AI incident analysis |

Interactive API documentation is available through Swagger UI at:

`http://127.0.0.1:8000/docs`

### Example Request

```json
{
  "traffic_mbps": 450.0,
  "latency_ms": 25.0,
  "packet_loss_pct": 4.1,
  "cpu_utilization_pct": 35.0,
  "active_connections": 1100
}
```

### Example Response

```json
{
  "predicted_anomaly": 1,
  "status": "Anomaly detected",
  "incident_analysis": "AI-generated incident analysis..."
}
```

## Project Structure

```text
opssignal-ai/
├── backend/
│   ├── agent/
│   │   ├── incident_agent.py
│   │   └── test_incident_agent.py
│   ├── api/
│   │   ├── main.py
│   │   └── schemas.py
│   ├── data/
│   │   └── generate_data.py
│   ├── evaluation/
│   │   ├── llm_evaluation.py
│   │   ├── ml_evaluation.py
│   │   └── regression.py
│   ├── models/
│   │   ├── anomaly_detection.py
│   │   ├── model_persistence.py
│   │   ├── predict_pipeline.py
│   │   └── train_pipeline.py
│   └── main.py
├── data/
│   ├── processed/
│   └── raw/
│       └── telecom_metrics.csv
├── frontend/
├── knowledge_base/
├── notebooks/
│   ├── 01_explore_data.ipynb
│   ├── 02_forecasting.ipynb
│   └── 03_anomaly_detection.ipynb
├── tests/
├── artifacts/
├── Dockerfile
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Google Cloud project with Vertex AI API enabled
- Google Cloud CLI
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd opssignal-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Google Cloud authentication

Authenticate using Application Default Credentials:

```bash
gcloud auth application-default login
```

Set your Google Cloud project:

```bash
gcloud config set project YOUR_PROJECT_ID
```

Enable the Vertex AI API:

```bash
gcloud services enable aiplatform.googleapis.com
```

### 5. Configure environment variables

Create a local `.env` file based on `.env.example`:

```env
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=global
```

Do not commit your `.env` file or credentials to GitHub.

### 6. Train the anomaly detection model

```bash
python -m backend.models.train_pipeline
```

This generates the trained model and evaluation metrics under the local `artifacts/` directory.

### 7. Start the FastAPI application

```bash
uvicorn backend.api.main:app --reload
```

Open Swagger UI:

`http://127.0.0.1:8000/docs`

## Running Tests

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

## Future Improvements

- Expand synthetic telecom data with more diverse incident scenarios.
- Improve anomaly detection through additional feature engineering and model evaluation.
- Implement time-series forecasting for network performance metrics.
- Add retrieval-augmented generation (RAG) using telecom troubleshooting documentation.
- Build an interactive Angular dashboard for network monitoring and incident analysis.
- Add AI agent evaluation and regression testing.
- Containerize the application with Docker.
- Deploy the application to Google Cloud Run.
- Add monitoring and observability for model and agent performance.

## Project Status

**Active development.**

This project is being developed incrementally to demonstrate practical AI engineering skills across machine learning, backend development, agentic AI, evaluation, and cloud deployment.

---

*OpsSignal AI — From network anomaly detection to AI-assisted incident analysis.*