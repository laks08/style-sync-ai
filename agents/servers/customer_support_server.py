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

from customer_support import run as support_run

load_dotenv()

app = FastAPI(title="CustomerSupport Service")


class InvokeRequest(BaseModel):
    query: str
    order_id: str


class InvokeResponse(BaseModel):
    response: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "customer-support"}


@app.post("/invoke", response_model=InvokeResponse)
def invoke(req: InvokeRequest):
    return InvokeResponse(response=support_run(req.query, req.order_id))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8004"))
    uvicorn.run(app, host="0.0.0.0", port=port)
