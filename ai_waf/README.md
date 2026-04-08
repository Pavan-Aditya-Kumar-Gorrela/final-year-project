# AI Agentic Web Intrusion Detection & Response System

A production-ready AI-powered Web Application Firewall that uses an advanced Agentic Engine and Explainable AI (SHAP) to intelligently mitigate web threats.

## 🌟 Features
- **Intelligent API Gateway**: Proxies requests, intercepting traffic for AI inspection.
- **MLP Inference**: Automatically detects anomalies (SQLi, XSS, DDoS) by adapting HTTP requests to UNSW-NB15 dataset vectors.
- **Agentic Decision Engine**: Doesn't just block—it manages context. Dynamically drops IP reputation and auto-blacklists persistent offenders.
- **Explainable AI (XAI)**: Generates precise SHAP log-odds feature contributions for transparency in blocking decisions.
- **Real-Time Live Ops**: Streams alert events over WebSockets to a gorgeous React + Tailwind + Recharts dashboard.

## 🚀 Quickstart using Docker (Recommended)

Make sure Docker and Docker Compose are installed on your machine.

```bash
cd "final year project/ai_waf"
docker-compose up --build
```

**Services Launched:**
- **Frontend Dashboard**: `http://localhost` (Port 80 via Nginx)
- **Backend API**: `http://localhost:8000/api/v1`
- **PostgreSQL Database**: Port `5432`

## 🧪 Simulation Testing

Once the system is up and running via Docker, you can run the provided simulator to barrage the gateway with both benign and malicious traffic, and watch the Agentic Engine react in real-time on your dashboard.

Ensure you have the `requests` library installed (`pip install requests`) locally.

```bash
cd "final year project/ai_waf"
python simulate_traffic.py
```

## 📁 Project Structure
- **/backend**: FastAPI asynchronous core API, SQLAlchemy DB schemas, WebSocket manager, and the highly efficient Agentic decision engine proxy middleware.
- **/frontend**: React + Vite + Tailwind CSS dashboard with Glassmorphism styles and complex Recharts integrations for Data Visualization.
- **/ml_model**: Contains the AI Inference engine (`model.py`), Explainability wrapper (`explainer.py`), and an optional training generator script for populating realistic joblib weights.
- **/nginx**: Nginx load balancing and reverse proxy configuration routing static chunks and API streams.
