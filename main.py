from fastapi import FastAPI
from pydantic import BaseModel
from data import SESSIONS, detect_anomalies
from agent import explain_anomaly
from emailer import send_anomaly_email

app = FastAPI(title="EV Anomaly Agent", version="1.0")

class SessionInput(BaseModel):
    session_id: str
    driver: str
    kwh: float
    duration_min: int
    date: str

@app.get("/")
def root():
    return {"status": "EV Anomaly Agent is running"}

@app.post("/run-agent")
def run_agent():
    anomalies = detect_anomalies(SESSIONS)

    if not anomalies:
        return {"status": "no anomalies found", "anomalies": []}

    results = []
    for session in anomalies:
        explanation = explain_anomaly(session)
        results.append({
            "session": session,
            "explanation": explanation
        })

    send_anomaly_email(results)

    return {
        "status": "complete",
        "anomalies_found": len(results),
        "results": [
            {
                "session_id": r["session"]["session_id"],
                "driver": r["session"]["driver"],
                "explanation": r["explanation"]
            }
            for r in results
        ]
    }

@app.post("/analyze-session")
def analyze_session(session: SessionInput):
    session_dict = session.dict()
    anomalies = detect_anomalies([session_dict])

    if not anomalies:
        return {"status": "normal", "message": "No anomaly detected"}

    explanation = explain_anomaly(anomalies[0])
    return {
        "status": "anomaly",
        "session_id": session.session_id,
        "driver": session.driver,
        "flags": anomalies[0]["anomaly_reasons"],
        "explanation": explanation
    }