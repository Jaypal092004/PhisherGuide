# PhisherGuide: Enterprise Phishing Detection & Response

A production-grade, multi-layered phishing detection system powered by ensemble machine learning (XGBoost, CNN+LSTM, GraphSAGE).

## 🚀 System Architecture

This system implements a sophisticated 6-layer pipeline for real-time threat detection and automated incident response:

1.  **Ingestion Layer**: Handles MIME email parsing and streaming data ingestion via Kafka.
2.  **Feature Engineering**: Extracts 30+ features including URL entropy, NLP embeddings (DistilBERT), and sender reputation.
3.  **Model Ensemble**: Combines predictions from:
    *   **XGBoost**: Structured metadata analysis.
    *   **CNN+LSTM**: Sequential URL character-level detection.
    *   **GraphSAGE (GNN)**: Sender relationship network analysis.
4.  **Risk Scoring**: Unified threat score (0-100) with SHAP explainability.
5.  **Automated Triage**: Decision logic for quarantine, flagging, or allow-listing.
6.  **Incident Response**: Automated password resets and session terminations for high-confidence threats.

---

## 🛠️ Tech Stack

*   **Backend**: FastAPI, Python 3.14+
*   **Database**: SQLite (Development) / PostgreSQL (Production)
*   **ML/AI**: XGBoost, Scikit-learn, SHAP, MLflow
*   **Streaming**: Confluent Kafka
*   **Frontend**: Vanilla JS + CSS (SOC Dashboard)

---

## 🚦 Quick Start

### 1. Installation

```bash
git clone https://github.com/Jaypal092004/PhisherGuide.git
cd PhisherGuide
poetry install
```

### 2. Configuration

Copy the example environment file and adjust variables:

```bash
cp .env.example .env
```

### 3. Running the Server

```bash
poetry run uvicorn src.api.main:app --reload
```

Access the dashboard at: `http://localhost:8000/dashboard`

---

## 📊 Dashboard Preview

The SOC Dashboard provides real-time visibility into:
*   Total messages scanned vs. phishing blocked.
*   Threat propagation trends.
*   Model contribution breakdown.
*   Network relationship graphs for sender domains.

---

## 🧪 Testing & Validation

Run the automated test suite to verify system integrity:

```bash
python scripts/test_all_functions.py
```

Simulate a phishing attack:

```bash
Invoke-RestMethod -Uri "http://127.0.0.1:8000/analyze" -Method Post -InFile "data/samples/test_phishing_payload.json" -ContentType "application/json"
```

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

**Developed for Advanced Cyber Security Monitoring.**
