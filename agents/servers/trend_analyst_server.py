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

from schemas import TrendResult
from trend_analyst import run as trend_run

load_dotenv()

app = FastAPI(title="TrendAnalyst Service")


class InvokeRequest(BaseModel):
    category: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "trend-analyst"}


@app.post("/invoke", response_model=TrendResult)
def invoke(req: InvokeRequest):
    return trend_run(req.category)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
