# StyleSync AI — Demo Recording Script

Run these in order. Have `.env` with `OLLAMA_API_KEY` set.

## 1. Local LangGraph pipeline (~30s)

```bash
cd agents
source .venv/bin/activate   # or: python3 -m venv .venv && pip install -r requirements.txt
set -a && source ../.env && set +a
python workflow.py
```

Show: OutfitRecommender → TrendAnalyst → InventoryManager → MarketingCopywriter logs and final copy.

## 2. Docker Compose (~1 min)

From repo root:

```bash
docker compose -f docker/docker-compose.yml up --build -d
curl http://localhost:8001/health
curl http://localhost:8003/health
curl -X POST http://localhost:8003/invoke \
  -H "Content-Type: application/json" \
  -d '{"age":28,"style_preference":"minimalist","occasion":"casual"}'
```

Show logs proving HTTP calls between containers:

```bash
docker compose -f docker/docker-compose.yml logs outfit-recommender | grep "HTTP POST"
```

## 3. Kubernetes + kagent (~2 min)

```bash
kubectl config use-context kind-stylsync
kubectl get agents,mcpservers -n kagent
kagent get tool -n kagent | head -20
kagent invoke -t "What are trending minimalist styles?" --agent trend-analyst -n kagent
kagent invoke -t "Recommend 3 casual minimalist outfits for age 28" --agent outfit-recommender -n kagent
```

Optional UI: `kagent dashboard`

## 4. Tear down (after recording)

```bash
docker compose -f docker/docker-compose.yml down
# kind delete cluster --name stylsync   # only if you want to remove K8s
```
