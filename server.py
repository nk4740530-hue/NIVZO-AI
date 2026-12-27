
import os
import base64

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

app = FastAPI(title="NIVAS AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if not API_KEY:
    client = None
else:
    client = genai.Client(api_key=API_KEY)


class ChatRequest(BaseModel):
    message: str


class MathRequest(BaseModel):
    question: str


class PromptRequest(BaseModel):
    prompt: str


def get_client():
    if client is None:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured."
        )
    return client


@app.get("/")
def home():
    return {
        "app": "NIVAS AI",
        "status": "Backend running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(data: ChatRequest):
    try:
        ai = get_client()

        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=data.message
        )

        return {"reply": response.text}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/math")
def math(data: MathRequest):
    try:
        ai = get_client()

        response = ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                "Solve this math question step by step. "
                "Explain in simple Hindi: " + data.question
            )
        )

        return {"result": response.text}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/image")
def image(data: PromptRequest):
    try:
        ai = get_client()

        response = ai.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=data.prompt
        )

        for part in response.parts:
            if part.inline_data is not None:
                raw = part.inline_data.data
                encoded = base64.b64encode(raw).decode("utf-8")

                mime = part.inline_data.mime_type or "image/png"

                return {
                    "reply": "Image generated successfully!",
                    "image_url": f"data:{mime};base64,{encoded}"
                }

        return {
            "reply": "No image was returned. Try another prompt."
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/video")
def video(data: PromptRequest):
    raise HTTPException(
        status_code=501,
        detail=(
            "Video generation is not configured yet. "
            "A supported video-generation service is required."
        )
    )
    
