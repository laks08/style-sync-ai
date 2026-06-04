import os
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent
if not (_root / "schemas.py").exists():
    sys.path.insert(0, str(_root.parent))

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from marketing_copywriter import run as copy_run

load_dotenv()

app = FastAPI(title="MarketingCopywriter Service")


class InvokeRequest(BaseModel):
    collection_name: str
    keywords: list[str]
    outfit_descriptions: list[str] | None = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "marketing-copywriter"}


@app.post("/invoke")
def invoke(req: InvokeRequest):
    return copy_run(req.collection_name, req.keywords, req.outfit_descriptions)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8005"))
    uvicorn.run(app, host="0.0.0.0", port=port)
