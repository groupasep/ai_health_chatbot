def generate_report(symptoms, diseases, remedies, file_path):
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("=== AI Health Report ===\n\n")
        f.write("Symptoms: " + symptoms + "\n")
        f.write("Possible Diseases: " + ", ".join(diseases) + "\n")
        f.write("Remedies:\n")
        for r in remedies:
            f.write("- " + r + "\n")
        f.write("\nThank you for using AI Health Assistant!")