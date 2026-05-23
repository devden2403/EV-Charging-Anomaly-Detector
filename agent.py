import anthropic
import os
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def explain_anomaly(session: dict) -> str:
    reasons = ", ".join(session["anomaly_reasons"])

    prompt = f"""You are an EV fleet operations analyst.

A charging session has been flagged as anomalous.

Session details:
- Driver: {session['driver']}
- Date: {session['date']}
- Energy delivered: {session['kwh']} kWh
- Duration: {session['duration_min']} minutes
- Flagged because: {reasons}

Write a 3-sentence plain-English explanation for a fleet manager:
1. What the anomaly is
2. What likely caused it
3. What the manager should check or do next

Be specific and practical. No jargon."""

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text