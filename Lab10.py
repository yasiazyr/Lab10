import requests
import pyttsx3
import json
import wave
import sys
import os
from vosk import Model, KaldiRecognizer

# Настройка синтеза речи
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 150)  # Скорость речи
tts_engine.setProperty('volume', 0.9)


def speak(text):
    # Озвучивание текста
    print(f"Ассистент: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()


def record_audio(duration=5, sample_rate=16000):
    # Запись с микрофона
    import pyaudio

    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=sample_rate,
                    input=True,
                    frames_per_buffer=4000)

    print("I am listening...")
    frames = []
    for _ in range(0, int(sample_rate / 4000 * duration)):
        data = stream.read(4000)
        frames.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    temp_file = "temp_audio.wav"
    wf = wave.open(temp_file, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
    wf.setframerate(sample_rate)
    wf.writeframes(b''.join(frames))
    wf.close()

    return temp_file


def recognize_speech(audio_file, model):
    # Распознавание речи
    wf = wave.open(audio_file, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())
    rec.SetWords(False)

    result = ""
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            res = json.loads(rec.Result())
            result += res.get("text", "")

    res_final = json.loads(rec.FinalResult())
    result += res_final.get("text", "")
    wf.close()
    os.remove(audio_file)

    return result.lower().strip()


def fetch_lorem_text(paragraphs=10, format_type='short'):
    # Получение текста сайта
    url = f"https://baconipsum.com/api/?type=meat-and-filler&paras={paragraphs}&format=text"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error receiving the text: {e}")
        return None


def save_as_html(content, filename="lorem_ipsum.html"):
    # Сохранить как HTML
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"<html><head><meta charset='utf-8'><title>Lorem Ipsum</title></head><body>{content}</body></html>")
    speak(f"The text is saved to a file {filename}")


def save_as_txt(content, filename="lorem_ipsum.txt"):
    # Сохранить как TXT
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    speak(f"The text is saved to a file {filename}")


def main():
    model = Model("model")
    speak("The voice assistant is running. Say the command.")

    current_text = None

    while True:
        audio_file = record_audio(duration=5)
        command = recognize_speech(audio_file, model)

        if not command:
            speak("I didn't hear you, repeat.")
            continue

        print(f"Recognized: {command}")


        if "создать" in command:
            speak("Creating a new text from the website")
            current_text = fetch_lorem_text()
            if current_text:
                speak("The text is received and stored in memory.")
            else:
                speak("Couldn't get the text.")


        elif "прочитай" in command:
            if current_text:
                speak("I'm reading the text:")
                # Озвучиваем первые 50 символов
                short_text = current_text[:50] + ("..." if len(current_text) > 50 else "")
                speak(short_text)
            else:
                speak("There is no created text. First, say 'create'.")


        elif "сохранить" in command:
            if current_text:
                save_as_html(current_text)
            else:
                speak("There is no text to save.")


        elif "текст" in command:
            if current_text:
                save_as_txt(current_text)
            else:
                speak("There is no text to save.")


        elif "выход" in command:
            speak("Good bye!")
            break

        else:
            speak("Unknown team. Available commands: создать, прочитай, сохранить, текст, выход")


if __name__ == "__main__":
    main()