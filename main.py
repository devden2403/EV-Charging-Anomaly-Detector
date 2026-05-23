from fastapi import FastAPI, Form
from pydantic import BaseModel
from data import SESSIONS, detect_anomalies
from agent import explain_anomaly
from emailer import send_anomaly_email
from caller import call_driver

app = FastAPI(title="EV Anomaly Agent", version="2.0")

# ── Config ───────────────────────────────────────────
# Replace this with your ngrok URL each time you restart ngrok
NGROK_URL = "https://jacket-poncho-enlisted.ngrok-free.dev"

# ── Models ───────────────────────────────────────────
class SessionInput(BaseModel):
    session_id: str
    driver: str
    kwh: float
    duration_min: int
    date: str

# ── Health check ─────────────────────────────────────
@app.get("/")
def root():
    return {"status": "EV Anomaly Agent v2.0 is running"}

# ── Main agent run ────────────────────────────────────
@app.post("/run-agent")
def run_agent():
    anomalies = detect_anomalies(SESSIONS)

    if not anomalies:
        return {"status": "no anomalies found"}

    results = []
    for session in anomalies:
        explanation = explain_anomaly(session)
        results.append({
            "session": session,
            "explanation": explanation
        })

    # Step 1 — Email fleet manager
    send_anomaly_email(results)
    print("📧 Email sent to fleet manager")

    # Step 2 — Call each affected driver
    for r in results:
        call_driver(
            driver_name=r["session"]["driver"],
            explanation=r["explanation"],
            ngrok_url=NGROK_URL
        )
        print(f"📞 Call initiated to {r['session']['driver']}")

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

# ── Handle driver keypress response ──────────────────
@app.post("/handle-response")
async def handle_response(Digits: str = Form(...)):
    print(f"📱 Driver pressed: {Digits}")

    if Digits == "1":
        print("✅ Driver acknowledged — will self-resolve")
        return {"status": "acknowledged"}

    elif Digits == "2":
        print("🚨 Driver needs help — escalating to fleet manager")
        send_anomaly_email([{
            "session": {
                "session_id": "ESCALATED",
                "driver": "Driver",
                "date": "today",
                "kwh": 0,
                "duration_min": 0,
                "anomaly_reasons": ["Driver requested support after automated call"]
            },
            "explanation": "Driver pressed 2 during automated call and needs fleet manager support immediately."
        }])
        return {"status": "escalated"}

    else:
        print("⚠️ No input received from driver")
        return {"status": "no_input"}

# ── Analyze single session ────────────────────────────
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