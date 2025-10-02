# chat/gemini_text.py
import google.generativeai as genai

# configure with your API key
genai.configure(api_key="AIzaSyAmuiqiHGycOTCoBkQrtVR4CA24KvG7EFc")

model = genai.GenerativeModel("gemini-1.5-flash")

def get_gemini_response(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"
