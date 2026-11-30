# OpsSignal AI - Telecom Network Anomaly Detection & AI Troubleshooting

OpsSignal AI is an AI-powered telecom network monitoring and troubleshooting prototype. It combines machine learning, retrieval-augmented generation (RAG), and agent orchestration to detect unusual network behaviour and generate contextual troubleshooting recommendations.

The project demonstrates an end-to-end applied AI engineering workflow, from synthetic data generation and model evaluation to API development, AI-assisted incident analysis, and containerized deployment.

> **Project status:** This is a portfolio prototype using synthetic telecom metrics. It is not connected to a live telecom network or production monitoring system.

## Features

### Machine Learning
- Synthetic telecom KPI dataset containing network traffic, latency, packet loss, CPU utilization, and active connections.
- Isolation Forest anomaly detection.
- Chronological training and testing split.
- Model evaluation using confusion matrix, precision, recall, and F1-score.
- Model persistence using Joblib.

### AI-powered incident analysis
- LangGraph workflow for incident analysis.
- Gemini model integration through Google Cloud Vertex AI.
- Retrieval-augmented generation using a telecom troubleshooting knowledge base.
- ChromaDB vector store for semantic retrieval.
- Contextual troubleshooting recommendations based on network metrics and retrieved documentation.

### Backend API
- FastAPI REST API.
- Single-record and batch anomaly prediction.
- AI-powered incident analysis endpoint.
- Pydantic request validation.
- Health-check endpoint.

### Frontend
- Angular dashboard.
- Network KPI input form.
- Anomaly detection results.
- AI-generated incident analysis.
- Responsive dashboard layout.

### Deployment
- Dockerized FastAPI backend.
- Google Cloud Artifact Registry for container image storage.
- Google Cloud Run for backend hosting.
- Firebase Hosting for Angular frontend deployment.
- Google Cloud service account authentication for Vertex AI.
- ChromaDB index bundled into the backend container image.

## Architecture

```mermaid
flowchart TD
    A["Synthetic Telecom KPI Dataset"] --> B["Data Preparation"]
    B --> C["Isolation Forest Model"]
    C --> D["Model Evaluation and Persistence"]

    E["Angular Dashboard"] --> F["FastAPI Backend"]
    F --> G["Anomaly Detection API"]
    G --> H["Isolation Forest Prediction"]

    F --> I["LangGraph Incident Agent"]
    I --> J["RAG Retrieval"]
    J --> K["ChromaDB Vector Store"]
    K --> L["Telecom Troubleshooting Knowledge Base"]

    I --> M["Gemini on Vertex AI"]
    M --> N["AI Incident Analysis"]

    H --> O["API Response"]
    N --> O
    O --> E
```

### Incident analysis workflow

When a user submits network metrics:

1. Angular sends the metrics to the FastAPI backend.
2. The Isolation Forest model evaluates the network metrics.
3. If an anomaly is detected, the incident analysis workflow is invoked.
4. LangGraph retrieves relevant troubleshooting information from ChromaDB.
5. Gemini uses the metrics and retrieved knowledge to generate an incident analysis.
6. FastAPI returns the prediction and analysis to Angular.

The retrieved documentation provides supporting guidance. The AI-generated analysis should be treated as recommendations and hypotheses, not confirmation of a root cause.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Machine Learning | Scikit-learn, Isolation Forest |
| Data Processing | Pandas, NumPy |
| Backend | FastAPI, Pydantic, Uvicorn |
| Agent Orchestration | LangGraph |
| LLM | Gemini |
| AI Platform | Google Cloud Vertex AI |
| RAG | LangChain, ChromaDB |
| Embeddings | Gemini Embedding |
| Frontend | Angular, TypeScript |
| Model Persistence | Joblib |
| Containerization | Docker |
| Testing | Pytest |

## Machine Learning

### Dataset

The project uses a synthetic telecom KPI dataset generated for demonstration and model evaluation.

The dataset contains 2,160 records with the following fields:

| Feature | Description |
|---|---|
| `timestamp` | Time associated with the network observation |
| `traffic_mbps` | Network traffic volume |
| `latency_ms` | Network latency |
| `packet_loss_pct` | Packet loss percentage |
| `cpu_utilization_pct` | CPU utilization percentage |
| `active_connections` | Number of active connections |
| `incident_type` | Synthetic incident category |
| `is_incident` | Ground-truth incident label used for evaluation |

The five network KPIs are used as model features. The incident label is reserved for evaluation and is not used as an input feature.

### Model

Isolation Forest is used to identify unusual patterns in network metrics.

The current baseline configuration uses:

- 100 estimators
- Contamination: 0.02
- Chronological 80/20 train-test split
- Five network KPI features

### Evaluation

The current baseline evaluation produced the following test results:

| Metric | Result |
|---|---:|
| Test records | 432 |
| Actual incidents | 3 |
| Predicted anomalies | 6 |
| Precision | 0.50 |
| Recall | 1.00 |
| F1-score | 0.667 |

Confusion matrix:

```text
[[428   1]
 [  2   1]]
```

**Important evaluation note:** The test set contains only three actual incident records. These results demonstrate the evaluation workflow, but the small number of positive examples makes the metrics unstable. They should not be interpreted as evidence of production-level detection performance.

## Retrieval-Augmented Generation (RAG)

OpsSignal AI uses RAG to provide the incident analysis agent with relevant telecom troubleshooting information.

### Knowledge base

The current knowledge base contains five Markdown documents:

- `high_latency.md`
- `network_congestion.md`
- `packet_loss.md`
- `high_cpu_utilization.md`
- `network_troubleshooting.md`

### RAG workflow

1. Load Markdown troubleshooting documents.
2. Split documents into smaller chunks.
3. Generate embeddings using Gemini Embedding.
4. Store the embedded chunks in ChromaDB.
5. Retrieve the three most relevant chunks for an incident query.
6. Pass the retrieved content to Gemini as supporting context.

ChromaDB is persisted locally or through a Docker volume so the vector store can be reused rather than rebuilt for every analysis.

## API Endpoints

The FastAPI backend exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/api/v1/predict` | Predict an anomaly for one KPI record |
| POST | `/api/v1/predict/batch` | Predict anomalies for multiple KPI records |
| POST | `/api/v1/analyze-incident` | Run anomaly detection and AI incident analysis |

Interactive API documentation is available at:

```text
http://localhost:8000/docs
```

### Example request

`POST /api/v1/analyze-incident`

```json
{
  "traffic_mbps": 850.0,
  "latency_ms": 180.0,
  "packet_loss_pct": 4.5,
  "cpu_utilization_pct": 92.0,
  "active_connections": 1200
}
```

The response includes the anomaly prediction and, when the analysis workflow succeeds, an AI-generated incident analysis.

## Project Structure

```text
opssignal-ai/
│
├── backend/
│   ├── agent/
│   │   ├── incident_agent.py
│   │   └── run_incident_agent_demo.py
│   │
│   ├── api/
│   │   ├── main.py
│   │   └── schemas.py
│   │
│   ├── data/
│   │   └── generate_data.py
│   │
│   ├── evaluation/
│   │   ├── llm_evaluation.py
│   │   ├── ml_evaluation.py
│   │   └── regression.py
│   │
│   ├── models/
│   │   ├── anomaly_detection.py
│   │   ├── classifier.py
│   │   ├── forecasting.py
│   │   ├── model_persistence.py
│   │   ├── train_pipeline.py
│   │   └── predict_pipeline.py
│   │
│   └── rag/
│       ├── __init__.py
│       ├── ingest.py
│       ├── vector_store.py
│       └── retrieve.py
│
├── data/
│   ├── processed/
│   └── raw/
│       └── telecom_metrics.csv
│
├── artifacts/
│   ├── isolation_forest.joblib
│   ├── evaluation_metrics.json
│   └── chroma_db/
│
├── frontend/
│   └── Angular application
│
├── knowledge_base/
│   ├── high_latency.md
│   ├── network_congestion.md
│   ├── packet_loss.md
│   ├── high_cpu_utilization.md
│   └── network_troubleshooting.md
│
├── notebooks/
├── tests/
├── Dockerfile
├── .dockerignore
├── requirements.txt
└── README.md
```

Generated model files and the ChromaDB database are runtime artifacts. They may be excluded from Git and regenerated when needed.

## Getting Started

### Prerequisites

- Python 3.11 or a compatible version supported by the dependencies
- Node.js and npm
- Angular CLI
- Docker Desktop
- A Google Cloud project with billing enabled
- Vertex AI API enabled
- Google Cloud Application Default Credentials (ADC)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd opssignal-ai
```

### 2. Set up the Python environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Configure Google Cloud

Enable the Vertex AI API:

```powershell
gcloud services enable aiplatform.googleapis.com --project YOUR_PROJECT_ID
```

Configure Application Default Credentials:

```powershell
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

Create a local `.env` file in the project root:

```env
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=global
```

Replace `YOUR_PROJECT_ID` with your actual Google Cloud project ID.

Do not commit `.env` files or credentials to GitHub.

### 4. Generate the synthetic dataset

```powershell
python -m backend.data.generate_data
```

This generates the synthetic telecom KPI dataset used by the model.

If the dataset already exists and you want to preserve it, you do not need to regenerate it.

### 5. Train the anomaly detection model

```powershell
python -m backend.models.train_pipeline
```

The training pipeline saves the trained model and evaluation metrics under `artifacts/`.

### 6. Start the FastAPI backend

```powershell
uvicorn backend.api.main:app --reload
```

Open the API documentation:

```text
http://localhost:8000/docs
```

### 7. Start the Angular frontend

Open a second terminal:

```powershell
cd frontend
npm install
ng serve
```

Open the application:

```text
http://localhost:4200
```

The Angular application communicates with the FastAPI backend running on port 8000.

### 8. Run the incident agent demo

From the project root:

```powershell
python -m backend.agent.run_incident_agent_demo
```

The agent uses the troubleshooting knowledge base and Gemini through Vertex AI. Ensure your Google Cloud credentials and project configuration are valid.

## Docker Deployment

The backend can be built and run as a Docker container.

### Build the image

From the project root:

```powershell
docker build -t opssignal-ai:latest .
```

### Run the container

The backend requires access to Google Cloud credentials for Vertex AI requests. The following example mounts the local Google Cloud configuration into the container.

```powershell
docker run -d `
  --name opssignal-api `
  -p 8000:8000 `
  --env GOOGLE_GENAI_USE_VERTEXAI=true `
  --env GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID `
  --env GOOGLE_CLOUD_LOCATION=global `
  --env GOOGLE_APPLICATION_CREDENTIALS=/root/.config/gcloud/application_default_credentials.json `
  --mount "type=bind,source=$env:APPDATA\gcloud,target=/root/.config/gcloud,readonly" `
  --mount "type=volume,source=opssignal-chroma,target=/app/artifacts/chroma_db" `
  opssignal-ai:latest
```

Replace `YOUR_PROJECT_ID` with the actual Google Cloud project ID.

The named Docker volume `opssignal-chroma` provides persistent storage for ChromaDB across container replacements.

Check the container:

```powershell
docker ps
docker logs opssignal-api
```

Check backend health:

```text
http://localhost:8000/health
```

To stop and remove the container:

```powershell
docker stop opssignal-api
docker rm opssignal-api
```

The named ChromaDB volume is not removed by these commands.

> **Credential security:** The mounted ADC configuration is for local development. Do not copy credentials into the Docker image, commit them to source control, or use a developer's personal credentials as a production authentication strategy. Use an appropriately configured service identity for a cloud deployment.

## Testing

Run the automated test suite from the project root:

```powershell
python -m pytest -v
```

The current test suite has passed **16 tests**.

Tests cover the implemented backend and machine-learning functionality. External Gemini calls should be treated separately from deterministic unit tests so that the test suite does not depend on live model availability.

## Screenshots

Screenshots can be added to the repository to demonstrate the working application.

Suggested folder:

```text
docs/
└── screenshots/
    ├── dashboard.png
    ├── anomaly-detection.png
    ├── ai-incident-analysis.png
    └── api-documentation.png
```

Once the screenshots have been added, include them in this README:

```markdown
## Application Screenshots

### Dashboard
![OpsSignal AI Dashboard](docs/screenshots/dashboard.png)

### Anomaly Detection
![Anomaly Detection](docs/screenshots/anomaly-detection.png)

### AI Incident Analysis
![AI Incident Analysis](docs/screenshots/ai-incident-analysis.png)
```

Use screenshots from the actual running application rather than mockups.

## Current Limitations

- The dataset is synthetic and does not represent live network telemetry.
- The anomaly detection model is a baseline and requires broader evaluation with more incident examples.
- AI-generated troubleshooting recommendations may contain incorrect or unverified hypotheses.
- The application currently relies on manually entered KPI values through the dashboard.
- The AI analysis requires access to Google Cloud Vertex AI.
- The project is a demonstration and has not been validated for production network operations.

## Roadmap

Potential enhancements:

- [ ] Automate KPI collection using the existing synthetic dataset as a live metric simulator.
- [ ] Add automatic anomaly detection on incoming metric records.
- [ ] Trigger AI incident analysis automatically when anomalies are detected.
- [ ] Display continuously updating metrics and alerts in Angular.
- [ ] Add incident history and persistence.
- [ ] Expand the dataset with more diverse incident scenarios.
- [ ] Improve ML evaluation using a larger and more representative test set.
- [ ] Explore integration with Prometheus or Google Cloud Monitoring.
- [ ] Add monitoring, logging, and performance evaluation for the AI workflow.

## Learning Objectives

This project explores practical implementation of:

- Machine learning model development and evaluation
- Anomaly detection for network metrics
- REST API development with FastAPI
- LLM integration through Google Cloud Vertex AI
- Agent orchestration using LangGraph
- Retrieval-augmented generation with ChromaDB
- Embedding generation and semantic search
- Angular frontend development
- Docker containerization
- End-to-end AI application architecture

## Disclaimer

OpsSignal AI is an educational and portfolio project. It uses synthetic data and generated AI recommendations. It is not intended to replace professional network monitoring, incident management, or operational decision-making systems.

## License

Add the license appropriate for your repository before distributing or reusing the project.
