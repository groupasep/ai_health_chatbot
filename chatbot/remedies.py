def get_remedies(diseases):
    """
    Returns friendly, human-like suggestions for each disease
    split into modern & ayurvedic remedies
    """
    modern = []
    ayurvedic = []

    for d in diseases:
        d_lower = d.lower()
        if d_lower in ["tuberculosis", "malaria", "hepatitis a", "typhoid", "flu", "covid-19"]:
            modern.append(f"{d}: Take prescribed medication. Make sure to follow doctor's advice.")
            ayurvedic.append(f"{d}: Rest well, stay hydrated, and include herbal teas like ginger or turmeric.")
        else:
            modern.append(f"{d}: Consult your doctor for the best medication.")
            ayurvedic.append(f"{d}: Maintain a healthy diet and use natural remedies like herbal decoctions.")

    return {"modern": modern, "ayurvedic": ayurvedic}