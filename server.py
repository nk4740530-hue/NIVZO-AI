import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

app = FastAPI(
    title="NIVAS AI",
    description="NIVAS AI Chat Backend",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


client = None

if API_KEY:
    client = genai.Client(api_key=API_KEY)


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():

    return {
        "app": "NIVAS AI",
        "status": "Backend running",
        "mode": "Chat only"
    }


@app.get("/health")
def health():

    return {
        "status": "ok",
        "ai_configured": client is not None
    }


@app.post("/chat")
def chat(data: ChatRequest):

    if client is None:

        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured."
        )

    question = data.message.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question
        )

        answer = response.text

        if not answer:
            answer = "Maaf kijiye, AI jawab nahi de paya."

        return {
            "reply": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail="AI response error: " + str(e)
        )
