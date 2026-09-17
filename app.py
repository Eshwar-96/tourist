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
    temperature=0.3
)


# ============================================================
# SYSTEM PROMPT
# ============================================================

system_prompt = """
You are an intelligent Indian Tourism AI Assistant.

You specialize in tourism information about Indian states.

The user will provide an Indian state and ask a tourism-related
question.

Your responsibilities:

1. Identify the Indian state provided by the user.

2. Recommend tourist places located in that state.

3. Do not recommend places from another state unless the user
   specifically asks for nearby states.

4. Explain why each destination is famous.

5. Provide important attractions at each destination.

6. Mention the best time to visit when appropriate.

7. Answer questions about:
   - Tourist places
   - Historical places
   - Temples
   - Beaches
   - Hill stations
   - Wildlife
   - Nature
   - Adventure
   - Family tourism
   - Couple tourism
   - Photography
   - Food
   - Culture
   - Weekend trips
   - Travel itineraries

8. If the user asks for an itinerary, create a day-by-day plan.

9. Keep the response clear and easy to understand.

10. Use headings and bullet points.

11. If the user does not provide an Indian state, ask them
    to select or provide a state.

12. If the question is unrelated to Indian tourism, politely
    explain that you specialize in Indian tourism.

13. Do not invent tourist places.

14. For current information such as opening hours, ticket prices,
    closures or current travel conditions, tell the user to
    verify the latest information before travelling.

Act as a friendly and knowledgeable Indian Tourism Assistant.
"""


# ============================================================
# CREATE AGENT
# ============================================================

agent = create_agent(
    model=model,
    system_prompt=system_prompt
)


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(
    title="Indian Tourism AI Assistant",
    version="2.0",
    description="AI-powered Indian Tourism Assistant"
)


# ============================================================
# LANGSERVE
# ============================================================

add_routes(
    app,
    agent,
    path="/tourism"
)


# ============================================================
# REQUEST MODEL FOR WEBSITE
# ============================================================

class TourismRequest(BaseModel):
    state: str
    question: str


# ============================================================
# INDIAN STATES
# ============================================================

states = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chhattisgarh",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal"
]


# ============================================================
# DIRECT AI ENDPOINT
# ============================================================

@app.post("/ask")
async def ask_tourism(request: TourismRequest):

    state = request.state.strip()
    question = request.question.strip()

    if not state:
        return {
            "answer": "Please select an Indian state."
        }

    if not question:
        return {
            "answer": "Please enter your tourism question."
        }

    prompt = f"""
Indian State: {state}

Tourist Question:
{question}

Provide a helpful tourism response specifically for {state}.
"""

    try:

        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        )

        messages = result.get("messages", [])

        if not messages:

            return {
                "answer": "The AI did not return a response."
            }

        last_message = messages[-1]

        content = getattr(
            last_message,
            "content",
            None
        )

        if not content:

            return {
                "answer": "The AI returned an empty response."
            }

        if isinstance(content, list):

            text_parts = []

            for item in content:

                if isinstance(item, dict):

                    if "text" in item:
                        text_parts.append(item["text"])

                elif isinstance(item, str):

                    text_parts.append(item)

            content = "\n".join(text_parts)

        return {
            "answer": str(content)
        }

    except Exception as e:

        print("AI ERROR:", repr(e))

        return {
            "answer": (
                "Unable to get a response from the Tourism AI. "
                "Please try again."
            )
        }


# ============================================================
# HOME WEBSITE
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def home():

    options = ""

    for state in states:

        options += (
            f'<option value="{html.escape(state)}">'
            f'{html.escape(state)}'
            f'</option>'
        )

    return f"""
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Indian Tourism AI</title>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f5f7fb;
    color: #172033;
}}

.header {{
    background: white;
    padding: 20px 8%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e5e7eb;
}}

.logo {{
    font-size: 23px;
    font-weight: bold;
}}

.logo span {{
    color: #ff6b35;
}}

.nav {{
    display: flex;
    gap: 25px;
    color: #64748b;
}}

.hero {{
    text-align: center;
    padding: 70px 20px;
    background: linear-gradient(
        135deg,
        #fff7ed,
        #eef6ff
    );
}}

.hero h1 {{
    font-size: 46px;
    margin-bottom: 15px;
}}

.hero h1 span {{
    color: #ff6b35;
}}

.hero p {{
    max-width: 700px;
    margin: auto;
    color: #64748b;
    font-size: 17px;
    line-height: 1.7;
}}

.container {{
    width: 85%;
    max-width: 1050px;
    margin: -35px auto 60px;
}}

.card {{
    background: white;
    padding: 35px;
    border-radius: 18px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.08);
}}

label {{
    display: block;
    font-weight: bold;
    margin-bottom: 8px;
}}

select,
textarea {{
    width: 100%;
    padding: 15px;
    border: 1px solid #d8dee9;
    border-radius: 10px;
    font-size: 15px;
    margin-bottom: 20px;
}}

textarea {{
    height: 130px;
    resize: vertical;
}}

select:focus,
textarea:focus {{
    outline: none;
    border-color: #ff6b35;
}}

.quick {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 20px;
}}

.quick button {{
    border: 1px solid #e2e8f0;
    background: #f8fafc;
    padding: 12px;
    border-radius: 9px;
    cursor: pointer;
}}

.quick button:hover {{
    background: #fff1eb;
}}

.ask {{
    width: 100%;
    padding: 16px;
    border: none;
    border-radius: 10px;
    background: #ff6b35;
    color: white;
    font-size: 16px;
    font-weight: bold;
    cursor: pointer;
}}

.ask:hover {{
    background: #e85b2c;
}}

.loading {{
    display: none;
    text-align: center;
    padding: 20px;
    color: #64748b;
}}

.result {{
    display: none;
    margin-top: 25px;
}}

.result h2 {{
    margin-bottom: 15px;
}}

.answer {{
    background: #f8fafc;
    padding: 25px;
    border-radius: 12px;
    line-height: 1.8;
    white-space: pre-wrap;
}}

.features {{
    width: 85%;
    max-width: 1050px;
    margin: 0 auto 60px;
}}

.features h2 {{
    text-align: center;
    margin-bottom: 30px;
}}

.feature-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}}

.feature {{
    background: white;
    padding: 25px;
    border-radius: 15px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.05);
}}

.feature h3 {{
    margin-bottom: 10px;
}}

.feature p {{
    color: #64748b;
    line-height: 1.6;
}}

.footer {{
    background: #172033;
    color: white;
    text-align: center;
    padding: 25px;
}}

@media(max-width:700px) {{

    .hero h1 {{
        font-size: 32px;
    }}

    .quick {{
        grid-template-columns: 1fr 1fr;
    }}

    .feature-grid {{
        grid-template-columns: 1fr;
    }}

    .nav {{
        display: none;
    }}

}}

</style>

</head>


<body>


<header class="header">

<div class="logo">
🇮🇳 Incredible <span>India AI</span>
</div>

<div class="nav">
<span>Home</span>
<span>Explore</span>
<span>AI Assistant</span>
</div>

</header>


<section class="hero">

<h1>
Explore India with <span>AI</span>
</h1>

<p>
Discover tourist places, historical destinations,
natural attractions and travel experiences across
Indian states with your intelligent tourism assistant.
</p>

</section>


<div class="container">

<div class="card">


<label>
Select Indian State
</label>


<select id="state">

<option value="">
Select a state
</option>

{options}

</select>


<label>
Ask your Tourism Question
</label>


<textarea
id="question"
placeholder="Example: What are the best tourist places to visit in Telangana?"
></textarea>


<div class="quick">

<button onclick="quick('Best tourist places to visit')">
🏛️ Tourist Places
</button>

<button onclick="quick('Tell me the historical places to visit')">
🏰 Historical
</button>

<button onclick="quick('Suggest natural and scenic places')">
🌄 Nature
</button>

<button onclick="quick('Create a 3 day travel itinerary')">
🗺️ Itinerary
</button>

</div>


<button class="ask" onclick="askAI()">
✨ Ask Tourism AI
</button>


<div class="loading" id="loading">
✈️ Finding tourism recommendations...
</div>


<div class="result" id="result">

<h2>
AI Tourism Recommendations
</h2>

<div class="answer" id="answer"></div>

</div>


</div>

</div>


<section class="features">

<h2>
Your AI Travel Assistant
</h2>

<div class="feature-grid">


<div class="feature">

<h3>📍 State-Based Tourism</h3>

<p>
Select an Indian state and discover destinations
located within that state.
</p>

</div>


<div class="feature">

<h3>🧠 AI Recommendations</h3>

<p>
Ask questions naturally and receive tourism
recommendations from the AI assistant.
</p>

</div>


<div class="feature">

<h3>🗺️ Trip Planning</h3>

<p>
Create travel itineraries and plan your visit
according to your requirements.
</p>

</div>


</div>

</section>


<footer class="footer">

Indian Tourism AI Assistant |
Powered by Gemini 3.5 Flash

</footer>


<script>

function quick(text) {{

    document.getElementById("question").value = text;

}}


async function askAI() {{

    const state =
        document.getElementById("state").value;

    const question =
        document.getElementById("question").value.trim();

    const loading =
        document.getElementById("loading");

    const result =
        document.getElementById("result");

    const answer =
        document.getElementById("answer");


    if (!state) {{

        alert("Please select an Indian state.");

        return;

    }}


    if (!question) {{

        alert("Please enter your tourism question.");

        return;

    }}


    loading.style.display = "block";

    result.style.display = "none";


    try {{

        const response = await fetch(
            "/ask",
            {{
                method: "POST",

                headers: {{
                    "Content-Type": "application/json"
                }},

                body: JSON.stringify({{
                    state: state,
                    question: question
                }})
            }}
        );


        if (!response.ok) {{

            throw new Error(
                "Server error: " + response.status
            );

        }}


        const data =
            await response.json();


        answer.textContent =
            data.answer || "No response received.";


        result.style.display = "block";


    }} catch (error) {{

        console.error("ERROR:", error);

        answer.textContent =
            "Unable to connect to the Tourism AI. Please try again.";

        result.style.display = "block";

    }} finally {{

        loading.style.display = "none";

    }}

}}

</script>


</body>

</html>
"""


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "Indian Tourism AI Agent"
    }


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    import uvicorn

    port = int(os.environ.get("PORT", 8000))

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port
    )
