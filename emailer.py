import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

load_dotenv()

def send_anomaly_email(anomalies_with_explanations: list):
    sender = os.getenv("GMAIL_USER")
    recipient = os.getenv("FLEET_MANAGER_EMAIL")
    password = os.getenv("GMAIL_APP_PASSWORD")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🚨 EV Fleet Alert — {len(anomalies_with_explanations)} Anomaly Detected"
    msg["From"] = sender
    msg["To"] = recipient

    body = "<h2>EV Charging Anomaly Report</h2>"
    for item in anomalies_with_explanations:
        s = item["session"]
        body += f"""
        <hr>
        <h3>⚠️ Session {s['session_id']} — {s['driver']}</h3>
        <p><b>Date:</b> {s['date']}</p>
        <p><b>Energy:</b> {s['kwh']} kWh over {s['duration_min']} minutes</p>
        <p><b>Flags:</b> {', '.join(s['anomaly_reasons'])}</p>
        <p><b>AI Analysis:</b><br>{item['explanation']}</p>
        """
    body += "<hr><p><i>Sent by EV Anomaly Agent — Phase 1</i></p>"

    msg.attach(MIMEText(body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipient, msg.as_string())

    print(f"✅ Email sent to {recipient}")