import os
import re
import time
import pyttsx3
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

# ✅ Ask Gemini AI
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

# ✅ Text input mode (type question → Gemini → speak)
def text_input_mode():
    while True:
        user_input = input("\n⌨️ You (text): ").strip()
        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit", "bye"]:
            speak("Goodbye Usama! Take care.")
            break

        print("🧠 Gemini is thinking...")
        reply = ask_gemini(user_input)
        print("📨 Gemini's reply:\n", reply)
        reply = clean_response(reply)
        speak(reply)

# ✅ Run only text → speech mode
if __name__ == "__main__":
    print("👋 Hello Usama! Type your question and I will answer in speech (type 'exit' to quit).\n")
    text_input_mode()
