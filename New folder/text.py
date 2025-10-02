import os
import re
import time

try:
    import google.generativeai as genai
except ImportError:
    print("Installing google-generativeai...")
    os.system("pip install google-generativeai")
    import google.generativeai as genai

# ✅ Gemini API configuration
genai.configure(api_key="AIzaSyAmuiqiHGycOTCoBkQrtVR4CA24KvG7EFc")  # Replace with your Gemini API key
model = genai.GenerativeModel("gemini-1.5-flash")

# ✅ Clean Gemini text
def clean_response(text):
    return re.sub(r'[`*_>#+\-]+', '', text).strip()

# ✅ Ask Gemini AI (text only)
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

# ✅ Main loop (Text input ➝ Text output)
def text_chat_loop():
    print("👋 Hello Usama! Type your question (type 'exit' to quit).\n")
    while True:
        user_input = input("🧑 You: ").strip()
        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("🤖 Gemini: Goodbye Usama! Take care.")
            break

        print("🧠 Gemini is thinking...")
        reply = ask_gemini(user_input)
        reply = clean_response(reply)
        print("🤖 Gemini:", reply, "\n")

        time.sleep(0.5)

if __name__ == "__main__":
    text_chat_loop()
