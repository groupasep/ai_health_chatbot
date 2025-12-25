def predict_disease(user_text, diseases_db):
    user_text = user_text.lower()

    matched = []

    for disease, info in diseases_db.items():
        score = 0
        for symptom in info.get("symptoms", []):
            if symptom.lower() in user_text:
                score += 1

        if score > 0:
            matched.append((disease, score, info))

    if not matched:
        return {
            "diseases": "No clear disease detected. Please provide more symptoms.",
            "medicines": "Consult a doctor.",
            "ayurvedic": "Rest, hydration, and healthy diet."
        }

    matched.sort(key=lambda x: x[1], reverse=True)
    top = matched[:3]

    disease_text = ""
    medicine_text = ""
    ayur_text = ""

    for d, s, info in top:
        disease_text += f"• {d}\n"
        medicine_text += f"• {', '.join(info.get('medicines', ['Consult doctor']))}\n"
        ayur_text += f"• {', '.join(info.get('ayurvedic', ['Rest']))}\n"

    return {
        "diseases": disease_text.strip(),
        "medicines": medicine_text.strip(),
        "ayurvedic": ayur_text.strip()
    }