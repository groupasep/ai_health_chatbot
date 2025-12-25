from flask import Flask, render_template, request, jsonify, send_file
import json, os
from io import BytesIO

from chatbot.doctor_finder import get_nearby_hospitals
from chatbot.gov_schemes import get_schemes
from chatbot.firebase_config import save_alert, fetch_alerts
from chatbot.translator import translate_text
from sms_alert import generate_health_alert  # new alert function

app = Flask(__name__)

# ================= LOAD DATA =================
DATA_FILE = os.path.join("data", "diseases.json")
with open(DATA_FILE, "r", encoding="utf-8") as f:
    diseases = json.load(f)

report_log = []
alert_sent_users = set()  # Track users who already received chat notification

# ================= HOME =================
@app.route("/")
def home():
    return render_template("index.html")

# ================= DISEASE DETECTION =================
def detect_diseases(text):
    results = []
    words = text.lower().split()
    for disease, info in diseases.items():
        symptoms = info.get("symptoms", [])
        match = sum(1 for s in symptoms for w in words if w in s.lower())
        if match > 0:
            confidence = int((match / len(symptoms)) * 100)
            results.append({
                "disease": disease,
                "confidence": confidence,
                "info": info
            })
    return sorted(results, key=lambda x: x["confidence"], reverse=True)[:3]

# ================= CHAT =================
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "").strip()
    lang = data.get("lang", "en")
    user = data.get("user_id", "anonymous")

    if not message:
        return jsonify({"reply": "Please enter your symptoms."})

    matches = detect_diseases(message)
    reply = ""
    diseases_for_report = []

    if not matches:
        reply = "Symptoms are not clear. Please provide more details."
    else:
        reply = "🩺 Possible Health Conditions:\n\n"
        for m in matches:
            reply += f"• {m['disease']} ({m['confidence']}%)\n"
            reply += f"Medicines: {', '.join(m['info'].get('medicines', []))}\n"
            reply += f"Ayurvedic: {', '.join(m['info'].get('ayurvedic', []))}\n"
            reply += f"Advice: {m['info'].get('advice', '')}\n\n"
            diseases_for_report.append(m["disease"])

    # Save report
    report_log.append({
        "Symptoms": message,
        "Diseases": diseases_for_report
    })

    # ================= CHAT ALERT (once per user) =================
    if user not in alert_sent_users:
        alert_sent_users.add(user)
        chat_alert = "⚠️ Health Alert: Check your Inbox for preventive health alerts."
        reply = chat_alert + "\n\n" + reply

        # Generate inbox-only alert (prevents duplication)
        generate_health_alert(user)

    return jsonify({"reply": translate_text(reply, lang)})

# ================= GOVERNMENT SCHEMES =================
@app.route("/government-schemes")
def government_schemes():
    return jsonify(get_schemes())  # Show all schemes, no truncation

# ================= NEARBY HOSPITALS =================
@app.route("/nearby-hospitals")
def nearby_hospitals():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    if lat is None or lon is None:
        return jsonify([{"name": "Location not provided"}])
    return jsonify(get_nearby_hospitals(lat, lon))

# ================= DOWNLOAD REPORT =================
@app.route("/download-report")
def download_report():
    if not report_log:
        return "No report available", 400
    content = "=== AI HEALTH REPORT ===\n\n"
    for r in report_log:
        content += f"Symptoms: {r['Symptoms']}\n"
        content += "Possible Diseases: " + ", ".join(r["Diseases"]) + "\n"
        content += "-" * 30 + "\n"
    buffer = BytesIO(content.encode("utf-8"))
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="health_report.txt",
        mimetype="text/plain"
    )

# ================= INBOX (SEPARATE WINDOW) =================
@app.route("/inbox")
def inbox():
    alerts = fetch_alerts()  # Shows all inbox alerts
    return render_template("inbox.html", alerts=alerts)

# ================= SYMPTOMS LIST API =================
@app.route("/symptoms-list")
def symptoms_list():
    """
    Return all unique symptoms from diseases.json
    Used for auto-suggestion in chatbot input.
    """
    symptom_set = set()
    for disease in diseases.values():
        for s in disease.get("symptoms", []):
            symptom_set.add(s.lower())
    return jsonify(sorted(symptom_set))

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True, port=8000)