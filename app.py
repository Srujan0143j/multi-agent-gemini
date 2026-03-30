from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from fastapi.responses import HTMLResponse

client = genai.Client(api_key="AIzaSyC4ua6UQepLc3AssIJf-0SRCJWS1G6rtgk")

app = FastAPI()

class Request(BaseModel):
    query: str

# 🧠 Multi-Agent Logic (Safe)
def run_agents(user_input):

    def safe(response):
        return response.text if hasattr(response, "text") else str(response)

    # Planner
    plan_prompt = f"Break this task into simple steps:\n{user_input}"
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=plan_prompt
    )
    plan = safe(response)

    # Worker
    work_prompt = f"Execute these steps:\n{plan}"
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=work_prompt
    )
    work = safe(response)

    # Summarizer
    final_prompt = f"Summarize this clearly:\n{work}"
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=final_prompt
    )
    final = safe(response)

    return final

@app.post("/chat")
def chat(req: Request):
    return {"response": run_agents(req.query)}

@app.get("/")
def home():
    with open("index.html") as f:
        return HTMLResponse(f.read())