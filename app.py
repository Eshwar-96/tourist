import os
import html

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from langserve import add_routes
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent


# ============================================================
# GEMINI MODEL
# ============================================================

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.2
)


# ============================================================
# TOURISM AGENT SYSTEM PROMPT
# ============================================================

system_prompt = """
You are an Indian Tourism AI Assistant.

Your main purpose is to recommend and explain tourist places
within the Indian state specified by the user.

IMPORTANT RESPONSE RULES:

1. Always focus on the Indian state selected or mentioned by the user.

2. Recommend only places that are located in that state.

3. Accuracy is extremely important. Do not invent tourist places,
   attractions, locations or facts.
