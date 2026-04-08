# AI Agentic WAF - End-to-End Architecture

This document describes the high-level design, decision-making engine, and technical implementation of the Agentic AI Web Application Firewall.

---

## 🏗️ 1. End-to-End System Flow

The system operates as a **Transparent Reverse Proxy**. Every request intended for the target server (`https://my-product-store-ui.onrender.com`) must first pass through our AI processing layer.

1.  **Request Capture**: User sends a request to the WAF (on port `8000`).
2.  **Feature Extraction**: The **FeatureExtractor** (`ml_model/feature_extractor.py`) parses the live HTTP request (method, headers, body length) and converts it into a **25-feature UNSW-NB15 vector**.
3.  **Blacklist Shortcut**: The **AgenticEngine** checks the database to see if the IP is already marked as `is_blocked = True`.
4.  **ML Inference**: If not blacklisted, the vector is passed to the **Keras MLP Model** (`ml_model/model.py`). The model returns a probability of the request being malicious.
5.  **Agentic Decision Trace**:
    - **Safe**: Proxied to the target server immediately.
    - **Suspicious (0.65 - 0.80)**: Allowed, but tagged for **Monitoring**. Reputation score is penalized.
    - **Malicious (> 0.80)**: Blocked with a 403 Forbidden status. IP reputation score is heavily penalized.
6.  **XAI Generation**: For all malicious/monitored requests, the **Explainer** (`ml_model/explainer.py`) computes **SHAP values** on-the-fly.
7.  **Auto-Blacklist**: If an IP's reputation score falls below a set threshold (e.g., 40.0), the engine **autonomously decides** to blacklist the IP permanently.

---

## 🧠 2. SHAP xAI - How does it work without a trained SHAP model?

One of the common misconceptions is that you need to train a *separate* "SHAP model." **You do not.**

**How it works in this project:**
- **GradientExplainer**: We use the `shap` Python library's `GradientExplainer`. It uses the existing **Keras weights** of your primary Intrusion Detection Model.
- **On-the-fly Computation**: It takes the *input request features* and the *primary model*, then mathematically calculates which features (e.g., source bytes vs packet count) caused the specific high-confidence result.
- **Why no API?**: Local SHAP computation is faster, more secure (no data sent to 3rd parties), and absolutely free. It requires no separate training phase—it just inspects your existing model at runtime.

---

## 🤖 3. Agentic AI Implementation

"Agentic AI" refers to the system's ability to act autonomously as an agent that remembers past behavior, rather than just treating every request as a one-off "stateless" decision.

### How it is implemented in this project:
1.  **Persistent Memory (Memory-as-a-State)**: 
    - Every IP has a record in the `IPReputation` table. 
    - The agent tracks the IP's overall "Health Score" (default 100).
2.  **Behavioral Penalty Logic**:
    - Instead of just blocking a single bad request, the agent tracks the *frequency* and *severity* of attacks. 
    - A subtle script-based crawl might lower the score to 80 (MONITOR).
    - A massive SQL injection attempt lowers it to 20 (BLOCK).
3.  **Autonomous Enforcement**:
    - The engine doesn't wait for a human administrator to click "Block IP". Once the score drops below the `AUTO_BLOCK_SCORE` threshold, the **Agentic Engine** updates the state to `is_blocked = True` on its own.
4.  **Feedback-Driven Confidence**:
    - The agent uses the **ML confidence** as a weighting factor for its own enforcement. This makes the system more robust—it is "cautious" with low-confidence detections and "aggressive" with high-confidence detections.

---

## 🛠️ 4. Technology Stack Summary

- **Frontend**: Vite + React + Tailwind + Recharts (Dynamic Dashboard).
- **Backend Framework**: FastAPI (High-performance asynchronous API).
- **AI Core**: TensorFlow / Keras (Neural Network), SHAP (Explainability).
- **Database**: Postgres (Supabase Cloud or local) or SQLite.
- **Gateway**: HTTPX (Asynchronous proxying).

---

## 🌐 5. Future API Alternatives
If you ever want to replace the local ML core with an API-based LLM or external service:
1.  **Security APIs**: Cloudflare, Signal Sciences (Enterprise alternatives).
2.  **LLM Pattern Matching**: You could update `engine.py` to send suspicious payloads to **OpenAI GPT-4o** or **Perplexity** to check for advanced evasion techniques, but this is much slower and more expensive than the current local Keras architecture.
