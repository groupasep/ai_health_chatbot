import firebase_admin
from firebase_admin import credentials, firestore
import os

# Initialize Firebase App
FIREBASE_KEY_PATH = os.path.join(os.path.dirname(__file__), "firebase_key.json")

if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_KEY_PATH)
    firebase_admin.initialize_app(cred)

db = firestore.client()
ALERTS_COLLECTION = "user_alerts"


def save_alert(user_id, message):
    """
    Save ONLY ONE health alert per user.
    If alert already exists → do nothing.
    """
    doc_ref = db.collection(ALERTS_COLLECTION).document(user_id)

    if doc_ref.get().exists:
        return  # Alert already saved, do not repeat

    doc_ref.set({
        "user": user_id,
        "message": message
    })


def fetch_alerts(user_id=None):
    """
    Fetch alerts safely.
    Returns list of:
    [{"user": user_id, "message": message}]
    """
    alerts = []

    if user_id:
        doc = db.collection(ALERTS_COLLECTION).document(user_id).get()
        if doc.exists:
            d = doc.to_dict()
            alerts.append({
                "user": d.get("user"),
                "message": d.get("message")
            })
    else:
        docs = db.collection(ALERTS_COLLECTION).stream()
        for d in docs:
            data = d.to_dict()
            alerts.append({
                "user": data.get("user"),
                "message": data.get("message")
            })

    return alerts