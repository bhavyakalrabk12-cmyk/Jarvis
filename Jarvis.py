import warnings
import os
import datetime
import calendar
import random
import wikipedia
import pygame
import pyttsx3
import speech_recognition as sr
import webbrowser
import openai

warnings.filterwarnings("ignore")

# Set your OpenAI API key
openai.api_key = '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'

# Initialize text-to-speech engine with a male voice
engine = pyttsx3.init()
voices = engine.getProperty('voices')
# Selecting a male voice, adjust the index as needed based on your system's available voices
for voice in voices:
    if "male" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

# Initialize Pygame mixer
pygame.mixer.init()

def talk(audio):
    engine.say(audio)
    engine.runAndWait()

def rec_audio():
    recog = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recog.listen(source)

    try:
        data = recog.recognize_google(audio)
        print("You said:", data)
        return data
    except sr.UnknownValueError:
        print("Assistant could not understand")
        return ""
    except sr.RequestError as ex:
        print("Request error from Google")
        return ""

def response(text):
    talk(text)

def call(text):
    action_call = "jarvis"
    return action_call in text.lower()

def today_date():
    now = datetime.datetime.now()
    date_now = datetime.datetime.today()
    week_now = calendar.day_name[date_now.weekday()]
    month_now = now.month
    day_now = now.day

    month_names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    ordinals = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th", "13th", "14th", "15th", "16th", "17th", "18th", "19th", "20th", "21st", "22nd", "23rd", "24th", "25th", "26th", "27th", "28th", "29th", "30th", "31st"]

    return f"Today is {week_now}, {month_names[month_now - 1]} the {ordinals[day_now - 1]}."

def say_hello():
    responses = ["How may I help you, sir?", "What can I do for you, sir?", "Sir, how may I assist you?"]
    return random.choice(responses)

def wiki_summary(text):
    try:
        query = text.lower().replace("jarvis", "").replace("search on wikipedia", "").strip()
        summary = wikipedia.summary(query, sentences=2)
        return summary
    except wikipedia.exceptions.DisambiguationError as e:
        options = e.options[:2]  # Limiting to first two options
        return f"There are multiple options. Did you mean {options[0]} or {options[1]}?"
    except wikipedia.exceptions.PageError:
        return "Sorry, no matching results found in Wikipedia."

def gpt_response(prompt):
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=150
    )
    return response.choices[0].text.strip()

def open_website(site):
    websites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "chat gpt": "https://chat.openai.com"
    }
    url = websites.get(site.lower())
    if url:
        webbrowser.open(url)
        return f"Opening {site}"
    else:
        return "Website not recognized."

pygame.init()

question_words = ["who", "what", "where", "when", "why", "how"]

while True:
    try:
        print("Waiting for trigger word 'Jarvis'...")
        while True:
            text = rec_audio()
            if call(text):
                talk(say_hello())
                break

        while True:
            text = rec_audio()
            speak = ""

            if any(word in text.lower() for word in question_words):
                speak += gpt_response(f"Answer this question: {text}")

            elif "search on wikipedia" in text.lower():
                speak += wiki_summary(text)

            elif "open" in text.lower():
                if "google" in text.lower():
                    speak += open_website("google")
                elif "youtube" in text.lower():
                    speak += open_website("youtube")
                elif "chat gpt" in text.lower():
                    speak += open_website("chat gpt")
                else:
                    speak += "Website not recognized."

            elif "time" in text.lower():
                now = datetime.datetime.now()
                meridien = "p.m." if now.hour >= 12 else "a.m."
                hour = now.hour if now.hour <= 12 else now.hour - 12
                minute = now.minute if now.minute >= 10 else f"0{now.minute}"
                speak += f" It is {hour}:{minute} {meridien}."

            elif "thank you" in text.lower() or "thanks" in text.lower():
                speak += "You're welcome, sir."
                break

            response(speak)

    except Exception as e:
        print(e)
        talk("I don't know that.")
