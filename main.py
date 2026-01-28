import speech_recognition as sr
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import os
import json
import openai
from config import apikey
import datetime
import random
import numpy as np



chatStr = ""
# https://youtu.be/Z3ZAJoi4x6Q
def chat(query):
    global chatStr
    print(chatStr)
    openai.api_key = apikey
    chatStr += f"Prince: {query}\n Happy: "
    response = openai.Completion.create(
        model="text-davinci-003",
        prompt= chatStr,
        temperature=0.7,
        max_tokens=256,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
    )
    say(response["choices"][0]["text"])
    chatStr += f"{response['choices'][0]['text']}\n"
    return response["choices"][0]["text"]


def ai(prompt):
    openai.api_key = apikey
    text = f"OpenAI response for Prompt: {prompt} \n *************************\n\n"

    response = openai.Completion.create(
        model="text-davinci-003",
        prompt=prompt,
        temperature=0.7,
        max_tokens=256,
        top_p=1,
        frequency_penalty=0,
        presence_penalty=0
    )
    # print(response["choices"][0]["text"])
    text += response["choices"][0]["text"]
    if not os.path.exists("Openai"):
        os.mkdir("Openai")

    # with open(f"Openai/prompt- {random.randint(1, 2343434356)}", "w") as f:
    with open(f"Openai/{''.join(prompt.split('intelligence')[1:]).strip() }.txt", "w") as f:
        f.write(text)

MODEL_PATH = "C:\\Users\\Prince\\PythonProject\\.venv\\Lib\\site-packages\\vosk\\"
SAMPLE_RATE = 16000 # Vosk models typically expect 16 kHz audio

# --- Load the Vosk Model Once at Startup ---
print("Loading Vosk AI model...")
if not os.path.exists(MODEL_PATH):
    print(f"Error: Model path not found at {MODEL_PATH}")
    print("Please download a Vosk model and update the MODEL_PATH variable.")
    exit()

model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)
print("Model loaded and ready.")

def say(text):
    # This remains your text-to-speech function
    print(f"Assistant says: {text}")
    # Use your OS specific command here (e.g., os.system(f'say "{text}"') on macOS)

def takeCommand():
    """Takes microphone input, transcribes using Vosk, and returns the command string."""
    duration = 4 # seconds to listen for each segment
    print("Listening...")

    # Define a callback function to process audio chunks as they arrive
    def callback(indata, frames, time, status):
        if status:
            print(status, flush=True)
        if any(indata):
            # Process the raw audio chunk with the Vosk recognizer
            if recognizer.AcceptWaveform(indata):
                result_json = recognizer.Result()
                # Parse the JSON string to get the text
                result_dict = json.loads(result_json)
                global query
                query = result_dict
                # Stop recording as soon as a full command is recognized
                raise sd.CallbackStop # Stops the sounddevice stream cleanly
        else:
            print('No input')

    query = ""
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, callback=callback, dtype='int16'):
        try:
            # sd.sleep() keeps the Python script running while the stream waits for input/callback stop
            sd.sleep(duration * 1000)
        except sd.CallbackStop:
            pass # Expected stop condition once speech is recognized

    print(f"You said: {query}")
    return query.lower()


if __name__ == '__main__':
    print('Welcome to Happy A.I')
    say("Happy A.I")
    while True:
        print("Listening...")
        query = takeCommand()

        sites = [["youtube", "https://www.youtube.com"], ["wikipedia", "https://www.wikipedia.com"], ["google", "https://www.google.com"],]
        for site in sites:
            if f"Open {site[0]}".lower() in query.lower():
                say(f"Opening {site[0]} sir...")
                webbrowser.open(site[1])

        if "open music" in query:
            musicPath = "/Users/Prince/Downloads/downfall-21371.mp3"
            os.system(f"open {musicPath}")

        elif "the time" in query:

            hour = datetime.datetime.now().strftime("%H")
            min = datetime.datetime.now().strftime("%M")
            say(f"Sir time is {hour} bajke {min} minutes")


        elif "Using A.I".lower() in query.lower():
            ai(prompt=query)

        elif "Jarvis Quit".lower() in query.lower():
            exit()

        elif "reset chat".lower() in query.lower():
            chatStr = ""

        else:
            print("Chatting...")
            chat(query)





        # say(query)