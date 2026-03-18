from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import httpx
import os
import json
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with your frontend URL in production, e.g. ["http://localhost:3000"]
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PlanRequest(BaseModel):
    destination: str = Field(..., min_length=1, max_length=100)
    style: str = Field(..., min_length=1, max_length=100)

HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"

@app.on_event("startup")
async def check_api_key():
    if not HF_API_KEY:
        raise RuntimeError("HF_API_KEY environment variable is not set.")

@app.post("/generate")
async def generate(plan: PlanRequest):
    prompt = f"""Generate a 3-day travel itinerary for {plan.destination} in {plan.style} style.
Return ONLY valid JSON with keys day1, day2, day3.
Each day should be an array of objects with "time" and "activity".
No explanation, no markdown, no preamble. Strict JSON only.
{{"""

    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 600,
            "temperature": 0.7,
            "return_full_text": False,  # Only return the completion, not the echoed prompt
        }
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"https://router.huggingface.co/models/{HF_MODEL}",
                headers={"Authorization": f"Bearer {HF_API_KEY}"},
                json=payload,
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail=f"HuggingFace API error {response.status_code}: {response.text}"
            )

        result = response.json()
        completion = result[0]["generated_text"]

        # Re-attach the opening brace we used to steer the model
        completion = "{" + completion

        # Extract the JSON block
        match = re.search(r"\{.*\}", completion, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in model output.")

        itinerary = json.loads(match.group(0))

        # Ensure all days exist
        for day in ["day1", "day2", "day3"]:
            if day not in itinerary:
                itinerary[day] = []

        return itinerary

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=502, detail=f"Model returned invalid JSON: {e}")
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Request to HuggingFace timed out.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))