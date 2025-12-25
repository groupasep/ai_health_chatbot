import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import speech_recognition as sr
import pyttsx3
from chatbot.nlp_model import extract_symptoms
from chatbot.disease_predictor import predict_disease
from chatbot.remedies import get_remedies

engine = pyttsx3.init()
r = sr.Recognizer()

VOICE_ENABLED = False  # 🔘 CHANGE TO True IF YOU WANT SPEAKING

def speak(text):
    if VOICE_ENABLED:
        engine.say(text)
        engine.runAndWait()

print("AI Health Chatbot started")
print("Type 'voice on' or 'voice off'")
print("Say symptoms or type them")

speak("Hello, I am your AI health assistant")

while True:
    try:
        print("\nListening...")
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source)

        user_input = r.recognize_google(audio)
        print("You:", user_input)

        if "exit" in user_input.lower():
            print("Bot: Goodbye. Take care.")
            speak("Goodbye. Take care.")
            break

        if "voice on" in user_input.lower():
            VOICE_ENABLED = True
            print("Bot: Voice enabled")
            speak("Voice enabled")
            continue

        if "voice off" in user_input.lower():
            VOICE_ENABLED = False
            print("Bot: Voice disabled")
            continue

        symptoms = extract_symptoms(user_input)
        diseases = predict_disease(symptoms)

        if not diseases:
            print("Bot: Please describe your symptoms clearly")
            speak("Please describe your symptoms clearly")
            continue

        for d in diseases:
            remedy = get_remedies(d)
            reply = f"""
Possible Disease: {d}
Medicine: {remedy['medicine']}
Ayurvedic Remedy: {remedy['ayurvedic']}
"""
            print("Bot:", reply)
            speak(reply)

    except sr.UnknownValueError:
        print("Bot: I could not understand, please repeat")
        speak("I could not understand, please repeat")

    except Exception as e:
        print("Error:", e)