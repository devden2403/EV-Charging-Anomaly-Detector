# EV Anomaly Agent

An AI agent that detects EV charging session anomalies, 
generates plain-English explanations using Claude, 
and alerts the fleet manager via email.

## Setup

1. Clone the repo
2. Create a virtual environment: `python3 -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill in your keys
6. Run: `uvicorn main:app --reload`

## Architecture

- `data.py` — mock session data and rule-based anomaly filter
- `agent.py` — Claude API integration for anomaly explanation
- `emailer.py` — Gmail SMTP alert routing
- `main.py` — FastAPI orchestration layer