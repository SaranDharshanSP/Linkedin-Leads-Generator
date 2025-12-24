from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

N8N_WEBHOOK = "https://automation.blissyai.com/webhook/lead-keywords"

class KeywordPayload(BaseModel):
    keywords: list[str]

@app.get("/")
def read_root():
    return {"status": "active", "message": "BlissyAI Lead Generator Backend is running"}

@app.post("/trigger")
def trigger(payload: KeywordPayload):
    r = requests.post(N8N_WEBHOOK, json={
        "keywords": payload.keywords
    })

    if r.status_code != 200:
        return {"message": "Failed to trigger workflow"}

    return {"message": "Workflow started. Sheet will update soon."}
