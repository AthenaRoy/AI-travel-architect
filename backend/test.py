# main.py
from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os

app = FastAPI()

class GenerateRequest(BaseModel):
    destination: str
    style: str

@app.post("/generate")
def generate(req: GenerateRequest):
    HF_API_KEY = os.getenv("HF_API_KEY")
    prompt = f"Generate a 3-day itinerary for {req.destination} in {req.style} style as strict JSON."
    response = requests.post(
        "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2",
        headers={"Authorization": f"Bearer {HF_API_KEY}"},
        json={"inputs": prompt},
        timeout=20
    )
    print("HF status:", response.status_code)
    print("HF text:", response.text)
    try:
        result = response.json()
    except Exception as e:
        return {"error": str(e), "text": response.text}
    return result