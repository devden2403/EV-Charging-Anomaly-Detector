SESSIONS = [
    {"session_id": "S001", "driver": "Ali Hassan", "kwh": 12.4, "duration_min": 62, "date": "2026-05-23"},
    {"session_id": "S002", "driver": "Priya Nair", "kwh": 0.3, "duration_min": 58, "date": "2026-05-23"},
    {"session_id": "S003", "driver": "Tom Wright", "kwh": 48.1, "duration_min": 61, "date": "2026-05-23"},
    {"session_id": "S004", "driver": "Sara Kim", "kwh": 11.8, "duration_min": 65, "date": "2026-05-23"},
]

def detect_anomalies(sessions):
    anomalies = []
    for s in sessions:
        reasons = []
        if s["kwh"] < 1.0:
            reasons.append("critically low energy delivered")
        if s["kwh"] > 40.0:
            reasons.append("unusually high energy delivered")
        if s["duration_min"] > 120:
            reasons.append("session duration too long")
        if reasons:
            s["anomaly_reasons"] = reasons
            anomalies.append(s)
    return anomalies