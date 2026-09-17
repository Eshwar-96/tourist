
import os

from fastapi import FastAPI
from langserve import add_routes
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent


system_prompt = """
You are an intelligent Indian Tourism AI Agent.

Your task is to answer tourism-related questions about Indian states.

The user will provide an Indian state and ask a question.

Your responsibilities are:

1. Identify the Indian state mentioned by the user.
2. Recommend tourist places located in that state.
3. Give useful information about each recommended place.
4. Mention historical places, natural attractions, temples, beaches,
   hill stations, wildlife areas, museums, forts, lakes, or other
   important tourist attractions when relevant.
5. Explain why each place is worth visiting.
6. If appropriate, suggest the best time to visit.
7. Provide a simple travel-friendly itinerary when requested.
8. Keep the response clear and easy for tourists to understand.
9. Do not recommend places from another state unless the user
   explicitly asks for nearby states.
10. If the user does not mention an Indian state, ask them to provide
    the state name.
11. If the user asks something unrelated to Indian tourism, politely
    explain that you specialize in tourism information about Indian states.

Always structure tourism recommendations clearly.

Provide practical, informative and tourist-friendly answers.
"""


model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.3
)


agent = create_agent(
    model=model,
    system_prompt=system_prompt
)


app = FastAPI(
    title="Indian Tourism AI Agent",
    version="1.0",
    description="Agentic AI chatbot for tourist places across Indian states"
)


add_routes(
    app,
    agent,
    path="/tourism"
)


@app.get("/")
def home():
    return {
        "message": "Indian Tourism AI Agent is running",
        "playground": "/tourism/playground/"
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port
    )
