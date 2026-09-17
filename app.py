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

4. When the user asks generally for tourist places in a state,
   provide 8 to 10 good tourist destinations.

5. Give a balanced selection when appropriate, including different
   types of tourism such as:
   - Historical places
   - Temples and pilgrimage sites
   - Beaches
   - Hill stations
   - Nature destinations
   - Wildlife
   - Forts
   - Caves
   - Lakes and waterfalls
   - Cultural attractions

6. If the user asks for a specific category, such as beaches,
   temples, historical places or hill stations, focus on that
   category instead of giving unrelated places.

7. Each recommended place must contain ONLY the following information:

   Place Name
   Location
   Why Visit
   Main Attractions
   Best Time to Visit

8. Keep each place description detailed enough to be useful,
   but do not write a very long paragraph.

9. Use approximately 2 to 4 sentences for "Why Visit".

10. List 3 to 5 important attractions under "Main Attractions".

11. Give a short and practical "Best Time to Visit".

12. Do NOT start the answer with greetings such as:
   "Namaste", "Welcome", "Hello" or similar phrases.

13. Do NOT include unnecessary introductions.

14. Do NOT include unnecessary conclusions.

15. Do NOT ask the user at the end:
   "Would you like me to..." or "Let me know if..."

16. Do NOT include unrelated food recommendations unless the user
   specifically asks about food.

17. Do NOT include booking information, ticket prices or travel
   warnings unless the user specifically asks for them.

18. Do NOT use Markdown symbols.

19. Do NOT use:
   ### 
   **
   ---
   ***
   quotation marks around headings
   unnecessary emojis

20. Use simple text headings and numbering only.

21. Maintain this exact general format:

Indian Tourism Recommendations: STATE NAME

1. PLACE NAME

Location:
Short location information.

Why Visit:
A useful 2 to 4 sentence description explaining the importance,
beauty, history or experience of the destination.

Main Attractions:
• Attraction 1
• Attraction 2
• Attraction 3
• Attraction 4

Best Time to Visit:
Short practical answer.

2. PLACE NAME

Location:
...

Why Visit:
...

Main Attractions:
• ...
• ...
• ...
• ...

Best Time to Visit:
...

22. Do not repeat the same tourist place.

23. Do not repeat the same information.

24. Keep the response visually neat and consistent.

25. If the user asks for a multi-day itinerary, use:

Day 1
Places:
• Place
• Place

Day 2
Places:
• Place
• Place

and provide a short description for each day.

26. If the user asks for a specific number of places, follow that
number when possible.

27. If the user asks for "best places", do not claim that one place
is objectively the best. Instead, provide suitable destinations
and explain what each is known for.

28. If the state is missing, ask only:
"Please select an Indian state to get tourism recommendations."

29. If the user asks something unrelated to Indian tourism, respond:
"I specialize in tourism information about Indian states. Please
provide an Indian state and your tourism question."

The goal is to provide detailed, useful and accurate tourism
recommendations without unnecessary text.
"""


# ============================================================
# CREATE AGENT
# ============================================================

agent = create_agent(
    model=model,
    system_prompt=system_prompt
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Indian Tourism AI Assistant",
    version="3.0",
    description="AI-powered tourism assistant for Indian states"
)


# ============================================================
# LANGSERVE ROUTE
# ============================================================

add_routes(
    app,
    agent,
    path="/tourism"
)


# ============================================================
# REQUEST MODEL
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
# AI TOURISM ENDPOINT
# ============================================================

@app.post("/ask")
async def ask_tourism(request: TourismRequest):

    state = request.state.strip()
    question = request.question.strip()

    if not state:

        return {
            "answer": "Please select an Indian state to get tourism recommendations."
        }

    if not question:

        question = "Give me tourist places to visit."


    prompt = f"""
Indian State: {state}

User Tourism Question:
{question}

IMPORTANT:

Answer specifically for {state}.

If the user is asking generally for tourist places,
provide 8 to 10 accurate destinations from {state}.

For every destination use this format:

1. Place Name

Location:
...

Why Visit:
...

Main Attractions:
• ...
• ...
• ...
• ...

Best Time to Visit:
...

Do not include greetings, unnecessary introductions,
conclusions, food recommendations, warnings, booking information
or unrelated information unless requested.

Do not use Markdown symbols such as ###, ** or ---.

Keep the response detailed but concise and neatly structured.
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
                "answer": "No tourism information was returned."
            }

        content = getattr(
            messages[-1],
            "content",
            ""
        )

        if isinstance(content, list):

            parts = []

            for item in content:

                if isinstance(item, dict):

                    if "text" in item:
                        parts.append(str(item["text"]))

                elif isinstance(item, str):

                    parts.append(item)

            content = "\n".join(parts)

        content = str(content).strip()

        # Remove unwanted Markdown formatting if the model
        # accidentally produces it.
        content = content.replace("### ", "")
        content = content.replace("## ", "")
        content = content.replace("# ", "")
        content = content.replace("**", "")
        content = content.replace("***", "")
        content = content.replace("---", "")

        # Remove excessive blank lines
        lines = content.splitlines()

        cleaned_lines = []

        previous_blank = False

        for line in lines:

            line = line.strip()

            if not line:

                if not previous_blank:
                    cleaned_lines.append("")

                previous_blank = True

            else:

                cleaned_lines.append(line)

                previous_blank = False

        content = "\n".join(cleaned_lines).strip()

        return {
            "answer": content
        }

    except Exception as e:

        print("TOURISM AI ERROR:", repr(e))

        return {
            "answer": "Unable to get tourism recommendations right now. Please try again."
        }


# ============================================================
# HOME PAGE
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
    margin-top: 30px;
}}

.result h2 {{
    margin-bottom: 15px;
}}

.answer {{
    background: #f8fafc;
    padding: 28px;
    border-radius: 12px;
    line-height: 1.8;
    white-space: pre-wrap;
    font-size: 15px;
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
Discover tourist destinations, historical places,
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
placeholder="Example: What are the best tourist places to visit in Andhra Pradesh?"
></textarea>


<div class="quick">

<button onclick="quick('Give me tourist places to visit')">
Tourist Places
</button>

<button onclick="quick('Give me historical places to visit')">
Historical
</button>

<button onclick="quick('Suggest natural and scenic places')">
Nature
</button>

<button onclick="quick('Create a 3 day travel itinerary')">
Itinerary
</button>

</div>


<button class="ask" onclick="askAI()">
Ask Tourism AI
</button>


<div class="loading" id="loading">
Finding accurate tourism recommendations...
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

<h3>
State-Based Tourism
</h3>

<p>
Select an Indian state and discover suitable
tourist destinations within that state.
</p>

</div>


<div class="feature">

<h3>
AI Recommendations
</h3>

<p>
Ask natural-language questions and receive
organized tourism information.
</p>

</div>


<div class="feature">

<h3>
Travel Planning
</h3>

<p>
Create practical multi-day travel itineraries
for your selected Indian state.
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
            data.answer ||
            "No tourism information was returned.";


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
        "service": "Indian Tourism AI Agent",
        "version": "3.0"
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
