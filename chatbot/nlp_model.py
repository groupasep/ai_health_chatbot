import spacy

nlp = spacy.load("en_core_web_sm")

def extract_symptoms(text):
    doc = nlp(text.lower())
    symptoms = []
    for token in doc:
        if token.pos_ in ["NOUN", "ADJ"]:
            symptoms.append(token.text)
    return list(set(symptoms))