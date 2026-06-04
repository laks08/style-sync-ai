import os
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent
if not (_root / "schemas.py").exists():
    sys.path.insert(0, str(_root.parent))

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

from outfit_recommender import run as recommend_run
from schemas import CustomerProfile, OutfitRecommendationResponse

load_dotenv()

app = FastAPI(title="OutfitRecommender Service")


@app.get("/health")
def health():
    return {"status": "ok", "service": "outfit-recommender"}


@app.post("/invoke", response_model=OutfitRecommendationResponse)
def invoke(req: CustomerProfile):
    return recommend_run(req)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8003"))
    uvicorn.run(app, host="0.0.0.0", port=port)
