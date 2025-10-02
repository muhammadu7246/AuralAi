from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),          # Chat frontend (your HTML template)
    path("ask/", views.ask_gemini, name="ask"), # API endpoint for messages
]
