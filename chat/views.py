import re
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import google.generativeai as genai

# Configure Gemini API key
genai.configure(api_key="AIzaSyCBOUERQhV1m_GAgKaRnfvw5yA7snOAt1s")
model = genai.GenerativeModel("gemini-2.5-flash")

def clean_response(text):
    return re.sub(r'[`*_>#+\-]+', '', text).strip()

# Home page (chat)
def home(request):
    return render(request, "chat/chat.html")

# Ask Gemini AI
@csrf_exempt  # Only for testing. Use CSRF token in production
def ask_gemini(request):
    if request.method == "POST":
        user_input = request.POST.get("message", "")
        if not user_input:
            return JsonResponse({"reply": "No message received."})
        try:
            response = model.generate_content(user_input)
            # Gemini v1.5 returns .text or .candidates[0].content.parts[0].text
            if hasattr(response, "text") and response.text:
                reply = clean_response(response.text)
            elif hasattr(response, "candidates") and response.candidates:
                reply = clean_response(response.candidates[0].content.parts[0].text)
            else:
                reply = "No response from Gemini."
            return JsonResponse({"reply": reply})
        except Exception as e:
            return JsonResponse({"reply": f"Error: {str(e)}"})
    return JsonResponse({"reply": "Invalid request method."})
