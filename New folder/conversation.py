import os
import re
import time
import webbrowser
import pyttsx3
import speech_recognition as sr
import threading

try:
    import google.generativeai as genai
except ImportError:
    print("Installing google-generativeai...")
    os.system("pip install google-generativeai")
    import google.generativeai as genai

# ✅ Gemini API configuration
genai.configure(api_key="AIzaSyAmuiqiHGycOTCoBkQrtVR4CA24KvG7EFc")  # Replace with your Gemini API key
model = genai.GenerativeModel("gemini-1.5-flash")

# Global flag for stopping speech
stop_speaking = False

# ✅ Clean Gemini text
def clean_response(text):
    return re.sub(r'[`*_>#+\-]+', '', text).strip()

# ✅ Speak response (runs in thread + can be stopped)
def speak(text):
    global stop_speaking
    stop_speaking = False  # reset before speaking

    def run_tts():
        global stop_speaking
        print("\n🤖 Gemini:\n")
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            engine.setProperty('volume', 1.0)

            chunks = re.findall(r'.{1,200}(?:\s+|$)', text)

            for chunk in chunks:
                if stop_speaking:
                    print("⏹ Speech interrupted, ready for new question.")
                    break
                chunk = chunk.strip()
                if not chunk:
                    continue
                print("🔊", chunk)
                engine.say(chunk)
                engine.runAndWait()
                time.sleep(0.05)

            engine.stop()
            del engine
        except Exception as e:
            print("❌ TTS Error:", e)

    # Run speech in background thread
    t = threading.Thread(target=run_tts)
    t.start()

# ✅ Stop speech immediately
def stop_speech():
    global stop_speaking
    stop_speaking = True

# ✅ Listen from microphone
def listen_to_user():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    with mic as source:
        print("🎤 Listening... (speak now)")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=12)
            stop_speech()  # Stop any ongoing speech when user talks
            text = recognizer.recognize_google(audio)
            print("🧑 You:", text)
            return text.strip()
        except sr.UnknownValueError:
            print("❗ Didn't understand your voice.")
        except sr.RequestError:
            print("❗ Could not reach Google Speech service.")
        return ""

# ✅ Ask Gemini AI (streaming)
def ask_gemini(prompt):
    try:
        response = model.generate_content(prompt, stream=True)
        full_reply = ""
        for chunk in response:
            if hasattr(chunk, "text") and chunk.text:
                full_reply += chunk.text
        return full_reply.strip() if full_reply else "I couldn't understand that."
    except Exception as e:
        print("❌ Gemini Error:", e)
        return "Something went wrong while connecting to Gemini."

# ✅ Open apps, sites, files
def open_anything(command):
    name = command.lower().replace("open", "").strip()
    speak(f"This file is opening: {name}")
    print(f"🧭 Opening: {name}")

    known_apps = {
        
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "camera": "microsoft.windows.camera:",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "explorer": "explorer.exe",
    "wordpad": "write.exe",
    "task manager": "taskmgr.exe",
    "powershell": "powershell.exe",
    "control panel": "control.exe",
    "settings": "ms-settings:",
    "run": "explorer.exe shell:::{2559a1f3-21d7-11d4-bdaf-00c04f60b9f0}",
    "system configuration": "msconfig.exe",
    "device manager": "devmgmt.msc",
    "services": "services.msc",
    "disk management": "diskmgmt.msc",
    "registry editor": "regedit.exe",
    "event viewer": "eventvwr.msc",
    "performance monitor": "perfmon.exe",
    
    # Microsoft Office
    "microsoft word": "winword.exe",
    "microsoft excel": "excel.exe",
    "microsoft powerpoint": "powerpnt.exe",
    "onenote": "onenote.exe",
    "outlook": "outlook.exe",
    
    # Browsers
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "firefox": "firefox.exe",
    "brave": "brave.exe",
    "opera": "opera.exe",

    # Websites
    "youtube": "https://youtube.com/",
    "google": "https://google.com/",
    "google docs": "https://docs.google.com/",
    "google sheets": "https://sheets.google.com/",
    "whatsapp": "https://web.whatsapp.com/",
    "telegram": "https://web.telegram.org/",
    "discord": "https://discord.com/",
    "zoom": "https://zoom.us/",
    "skype": "https://web.skype.com/",
    "teams": "https://teams.microsoft.com/",
    "google meet": "https://meet.google.com/",
    "slack": "https://slack.com/",
    "messenger": "https://www.messenger.com/",
    "spotify": "https://open.spotify.com/",
    "netflix": "https://www.netflix.com/",
    "tiktok": "https://www.tiktok.com/",
    "instagram": "https://www.instagram.com/",

    # Dev Tools
    "visual studio": "devenv.exe",
    "visual studio code": "code.exe",
    "android studio": "studio64.exe",
    "xampp": "xampp-control.exe",
    "postman": "Postman.exe",
    "sql server": "ssms.exe",
    "git bash": "git-bash.exe",
    "node": "node.exe",
    "python": "python.exe",
    "docker": "docker.exe",

    # Compression
    "winrar": "winrar.exe",
    "7-zip": "7zFM.exe",
    }

    for key, path in known_apps.items():
        if key in name:
            try:
                os.startfile(path)
                return True
            except Exception as e:
                print(f"❌ Could not open {key}:", e)
                speak(f"Failed to open {key}")
                return False

    if os.path.exists(name):
        try:
            os.startfile(name)
            return True
        except Exception as e:
            print("❌ Failed to open file/folder:", e)
            speak("Could not open the file or folder.")
            return False

    try:
        if "." not in name:
            url = f"https://www.{name}.com"
        else:
            url = name if name.startswith("http") else f"https://{name}"
        webbrowser.open(url)
        return True
    except Exception as e:
        print("❌ Failed to open website:", e)

    speak("Sorry, I couldn't open it.")
    return False

# ✅ Main loop
def auto_listen_chat_loop():
    print("👋 Hello Usama! Speak anytime (Ctrl+C to stop).\n")
    while True:
        try:
            user_input = listen_to_user()
            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "bye"]:
                speak("Goodbye Usama! Take care.")
                break

            if user_input.lower().startswith("open "):
                open_anything(user_input)
                continue

            print("🧠 Gemini is thinking...")
            reply = ask_gemini(user_input)
            print("📨 Gemini's reply:\n", reply)
            reply = clean_response(reply)
            speak(reply)

            time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Program manually exited (Ctrl+C).")
            break

if __name__ == "__main__":
    auto_listen_chat_loop()
