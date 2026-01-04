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
def health():
    return {"status": "active"}

@app.post("/trigger")
def trigger(payload: KeywordPayload):
    print("\n================= TRIGGER CALLED =================")
    print("Keywords received:", payload.keywords)

    r = requests.post(
        N8N_WEBHOOK,
        json={"keywords": payload.keywords},
        timeout=300
    )

    print("n8n HTTP status:", r.status_code)

    if r.status_code != 200:
        print("❌ n8n failed")
        return {
            "status": "error",
            "message": "Failed to trigger workflow"
        }

    data = r.json()

    print("🔽 RAW n8n RESPONSE:")
    print(data)

    # Handle array response
    if isinstance(data, list) and len(data) > 0:
        data = data[0]
        print("ℹ️ Using first item from array")

    sheet_url = data.get("sheet_url").replace("=", "")

    print("📄 Extracted sheet_url:", sheet_url)
    print("=================================================\n")

    if sheet_url:
        return {
            "status": "success",
            "sheet_url": sheet_url
        }

    return {
        "status": "error",
        "message": "Workflow finished but sheet URL missing"
    }
