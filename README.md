# StyleSync AI

Multi-agent AI backend for a fictional fashion e-commerce company. Five LangChain agents collaborate on customer outfit recommendations, with deployment paths from local Python → Docker → Kubernetes (kagent + kmcp).

## Architecture

```mermaid
flowchart TD
    subgraph pipeline [Customer Pipeline]
        CR[CustomerProfile]
        OR[OutfitRecommender]
        TA[TrendAnalyst]
        IM[InventoryManager]
        MC[MarketingCopywriter]
        CR --> OR
        OR --> TA
        OR --> IM
        OR --> MC
    end

    subgraph standalone [Standalone]
        CS[CustomerSupport]
    end

    subgraph docker [Docker Layer]
        S1[trend-analyst :8001]
        S2[inventory-manager :8002]
        S3[outfit-recommender :8003]
        S4[customer-support :8004]
        S5[marketing-copywriter :8005]
        S3 -->|HTTP| S1
        S3 -->|HTTP| S2
    end

    subgraph k8s [Kubernetes Layer]
        FT_MCP[fashion-trends-mcp]
        INV_MCP[inventory-mcp]
        TA_CRD[trend-analyst Agent]
        IM_CRD[inventory-manager Agent]
        OR_CRD[outfit-recommender Agent]
        TA_CRD --> FT_MCP
        IM_CRD --> INV_MCP
        OR_CRD --> TA_CRD
        OR_CRD --> IM_CRD
    end
```

## Quick Start

### Prerequisites

- Python 3.11+
- [Ollama Cloud](https://ollama.com) API key (`gpt-oss:120b`)
- Docker (for containerised run)
- kind, kubectl, helm, kmcp, kagent (for Kubernetes deployment)

### 1. Environment

```bash
cp .env.example .env
# Edit .env and set OLLAMA_API_KEY=your_key_here
```

### 2. Local Agents

```bash
cd agents
pip install -r requirements.txt

# Smoke test individual agents
python trend_analyst.py
python inventory_manager.py
python outfit_recommender.py
python customer_support.py
python marketing_copywriter.py

# Full LangGraph pipeline
python workflow.py
```

### 3. Docker Compose

From the repo root:

```bash
docker compose -f docker/docker-compose.yml up --build
```

Verify health and invoke:

```bash
curl http://localhost:8001/health
curl -X POST http://localhost:8003/invoke \
  -H "Content-Type: application/json" \
  -d '{"age":28,"style_preference":"minimalist","occasion":"casual"}'
```

OutfitRecommender calls TrendAnalyst and InventoryManager over HTTP via Docker service names (`TREND_ANALYST_URL`, `INVENTORY_URL`).

### 4. MCP Servers (kmcp)

```bash
# Prerequisites: kind cluster + kagent + kmcp CLI
kind create cluster --name stylsync
export KAGENT_DEFAULT_MODEL_PROVIDER=ollama
kagent install --profile minimal

# Ollama API key (do not commit real key to git)
kubectl create secret generic ollama-api-key \
  --from-literal=apiKey=$OLLAMA_API_KEY \
  -n kagent

# Build images and load into kind
cd mcp-servers/fashion-trends-mcp
kmcp build -t fashion-trends-mcp:latest --kind-load --kind-load-cluster stylsync
cd ../inventory-mcp
kmcp build -t inventory-mcp:latest --kind-load --kind-load-cluster stylsync

# Deploy MCPServer CRDs (or: kmcp deploy -n kagent after adding framework to kmcp.yaml)
kubectl apply -f k8s/fashion-trends-mcp.yaml
kubectl apply -f k8s/inventory-mcp.yaml

kubectl get mcpservers -n kagent
kagent get tools --mcp-server fashion-trends-mcp
```

Local MCP run (no cluster):

```bash
cd mcp-servers/fashion-trends-mcp
pip install "mcp[cli]>=1.0.0"
python src/main.py
```

### 5. Kubernetes Agents (kagent)

Wait until `kagent-controller` and `kagent-postgresql` pods are Running before chatting with agents.

```bash
kubectl apply -f k8s/model-config.yaml
kubectl apply -f k8s/trend-analyst-agent.yaml
kubectl apply -f k8s/inventory-manager-agent.yaml
kubectl apply -f k8s/outfit-recommender-agent.yaml

kubectl get agents,mcpservers,modelconfigs -n kagent
kagent invoke -t "What are trending minimalist styles?" --agent trend-analyst -n kagent
kagent invoke -t "Recommend 3 casual minimalist outfits" --agent outfit-recommender -n kagent
```

## Project Structure

```
agents/           LangChain agents, schemas, workflow, FastAPI servers
docker/           Dockerfiles + docker-compose.yml
mcp-servers/      fashion-trends-mcp, inventory-mcp (kmcp-compatible)
k8s/              ModelConfig, Secret, Agent CRDs
```

## Design Decisions

StyleSync AI uses a layered architecture so each deployment stage builds on the previous one without rewriting agent logic. All five agents share Pydantic schemas (`agents/schemas.py`) and use LangChain's `create_react_agent` with Ollama Cloud as the LLM backend. Mock tools return realistic fashion data — trend categories, SKU inventories, and order records — so the system demonstrates real agent orchestration without external API dependencies.

The OutfitRecommender acts as the orchestrator in the customer pipeline. It wraps TrendAnalyst and InventoryManager as StructuredTools, calling them directly in local mode or over HTTP when `TREND_ANALYST_URL` and `INVENTORY_URL` are set. Tool results are treated as the source of truth for structured output, with defensive parsing as a fallback when LLM responses are unstructured. This pattern keeps the pipeline reliable even when the model produces free-form text.

LangGraph wires the end-to-end workflow: OutfitRecommender produces three outfit recommendations, then MarketingCopywriter generates headline, body, and CTA copy from trend keywords and outfit descriptions. CustomerSupport remains standalone, handling order lookups independently.

For Kubernetes, MCP servers expose agent tools as first-class CRDs via kmcp, while kagent Agent CRDs reference those MCP servers and enable agent-to-agent (A2A) calls on the outfit-recommender. The outfit-recommender agent delegates to trend-analyst and inventory-manager agents while also having direct MCP tool access.

**What was easy:** Mock data design, Pydantic schemas, and the LangGraph two-node pipeline mapped cleanly to the spec. Dockerising with FastAPI wrappers was straightforward once the HTTP mode gate was in place.

**What was hard:** LangGraph agent output parsing requires defensive handling — tool message extraction is more reliable than parsing LLM JSON. The kagent/kmcp toolchain has significant setup overhead (kind cluster, CRD installation, secret management) compared to local development.

**With more time:** Add integration tests for both direct and HTTP agent modes, implement real database backends behind the mock tools, add observability (structured logging, OpenTelemetry traces across agent calls), and build a simple frontend to submit customer profiles and display outfit + copy results.

## Ports

| Service | Port |
|---------|------|
| trend-analyst | 8001 |
| inventory-manager | 8002 |
| outfit-recommender | 8003 |
| customer-support | 8004 |
| marketing-copywriter | 8005 |

## License

Take-home project for ThinkVerge AI Engineer role.
