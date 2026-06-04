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

from inventory_manager import run as inventory_run
from schemas import InventoryResult

load_dotenv()

app = FastAPI(title="InventoryManager Service")


class InvokeRequest(BaseModel):
    style: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "inventory-manager"}


@app.post("/invoke", response_model=InventoryResult)
def invoke(req: InvokeRequest):
    return inventory_run(req.style)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
