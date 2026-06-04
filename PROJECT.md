# StyleSync AI — Multi-Agent System
## Full Project Context for Cursor Composer

> **How to use this file:** In Cursor Composer (Cmd+I), type `@PROJECT.md` to inject this
> context before any prompt. Always reference it when building a new stage. You do NOT need
> to paste the whole thing — just `@PROJECT.md` and Cursor will read it.

---

## 1. What This Project Is

A take-home assignment for an AI Engineer (Agentic AI) role at ThinkVerge.

Build a multi-agent AI backend for a fictional fashion e-commerce company called **StyleSync AI**.
Five AI agents collaborate to handle customer requests. The system is deployed on Kubernetes using
two specific frameworks: **kagent** (runs AI agents as K8s resources) and **kmcp** (deploys MCP
tool servers to K8s).

---

## 2. Architecture

### Agent Flow

```
Customer Request
        |
        v
 OutfitRecommender  ---calls--->  TrendAnalyst Agent
  (orchestrator)    ---calls--->  InventoryManager Agent
        |
        (merges results)
        |
        v
 MarketingCopywriter
        |
        v
 Final Response

 CustomerSupport  (standalone — does NOT participate in the above pipeline)
```

### Deployment Stack

```
Layer 1 — Python (local)
  LangChain agents + LangGraph pipeline + mock tools

Layer 2 — Docker
  Each agent wrapped in FastAPI, running as a container
  Agents call each other over HTTP via docker-compose network

Layer 3 — Kubernetes (kind local cluster)
  kmcp  → deploys MCP servers as MCPServer CRDs
  kagent → deploys agents as Agent CRDs, wired to MCP servers

LLM Backend — Ollama Cloud
  Model: gpt-oss:120b via https://ollama.com API
  Auth: OLLAMA_API_KEY env var
```

---

## 3. Tech Stack (do not deviate)

| Concern | Choice |
|---|---|
| Language | Python 3.11+ |
| Agent framework | LangChain + LangGraph |
| LLM | Ollama Cloud `gpt-oss:120b` |
| Agent API servers | FastAPI + uvicorn |
| Containers | Docker + docker-compose |
| MCP servers | kmcp (Python scaffold) |
| Local K8s cluster | kind |
| K8s agent layer | kagent + kmcp |
| Schema validation | Pydantic v2 |

---

## 4. Exact Folder Structure

```
stylsync-ai/
├── .cursorrules
├── .env                          ← OLLAMA_API_KEY=... (never commit)
├── .gitignore
├── PROJECT.md
├── README.md
│
├── agents/
│   ├── schemas.py                ← shared Pydantic models (build first)
│   ├── trend_analyst.py
│   ├── inventory_manager.py
│   ├── outfit_recommender.py
│   ├── customer_support.py
│   ├── marketing_copywriter.py
│   ├── workflow.py               ← LangGraph pipeline
│   └── requirements.txt
│
├── mcp-servers/
│   ├── fashion-trends-mcp/       ← kmcp init output
│   │   └── main.py
│   └── inventory-mcp/            ← kmcp init output
│       └── main.py
│
├── k8s/
│   ├── model-config.yaml
│   ├── ollama-secret.yaml        ← K8s Secret for API key
│   ├── trend-analyst-agent.yaml
│   ├── inventory-manager-agent.yaml
│   └── outfit-recommender-agent.yaml
│
└── docker/
    ├── trend_analyst.Dockerfile
    ├── inventory_manager.Dockerfile
    ├── outfit_recommender.Dockerfile
    ├── customer_support.Dockerfile
    ├── marketing_copywriter.Dockerfile
    └── docker-compose.yml
```

---

## 5. Stage Requirements and Scoring

### Stage 1 — Agent Design & Local Prototyping (20 pts)

Build 5 agents using LangChain. Each agent must have:
- A defined system prompt scoped to its role
- At least 1 custom tool (LangChain Tool or StructuredTool)
- Clear input/output schema using Pydantic v2

**Agent specs:**

| Agent | Input | Output | Required Tool |
|---|---|---|---|
| TrendAnalyst | category: str | TrendResult | `mock_trend_search(category)` |
| InventoryManager | style: str | InventoryResult | `mock_inventory_lookup(style)` |
| OutfitRecommender | CustomerProfile | OutfitRecommendationResponse | Wraps TrendAnalyst + InventoryManager as tools |
| CustomerSupport | query + order_id | str response | `mock_order_lookup(order_id)` |
| MarketingCopywriter | collection_name + keywords | dict with copy | LLM only, no external tool |

**Scoring:** 4 pts per working agent (prompt + tool + runs locally) = 20 pts.
Partial: 2 pts per agent if it runs but has no custom tool.

**Mock data rules:** All tools return stubbed/hardcoded data. No real external APIs needed.
Mock data must look realistic (real fashion terms, real-looking SKU IDs, real prices).

---

### Stage 2 — Agent Orchestration Workflow (20 pts)

Wire agents using **LangGraph StateGraph**.

```
CustomerRequest
      |
      v
OutfitRecommender ----calls----> TrendAnalyst
      |             ----calls----> InventoryManager
      |
      v
MarketingCopywriter (receives OutfitRecommender output)
      |
      v
Final response: outfit recommendations + marketing copy
```

**Scoring:**
- 10 pts: Full pipeline runs end-to-end locally
- 5 pts: Agent-to-agent calls are explicit (not a single mega-prompt)
- 5 pts: Each agent's intermediate output is logged/visible

**Requirement:** Each node in LangGraph must print its output before passing state forward.

---

### Stage 3 — Containerisation (10 pts)

- Dockerfile for each agent service
- Each agent exposes an HTTP endpoint via FastAPI
- `docker-compose.yml` starts all agents and they can call each other over HTTP (not just localhost)

**Port assignments:**
- trend-analyst: 8001
- inventory-manager: 8002
- outfit-recommender: 8003
- customer-support: 8004
- marketing-copywriter: 8005

**Scoring:**
- 5 pts: All agents run with `docker-compose up`
- 3 pts: Agents call each other over HTTP (OutfitRecommender calls TrendAnalyst and InventoryManager by service name, not localhost)
- 2 pts: README with build and run instructions

---

### Stage 4 — MCP Server Deployment with kmcp (20 pts)

Convert at least 2 agent tools into proper MCP servers. Deploy to Kubernetes using kmcp.

**Required MCP servers:**

`fashion-trends-mcp` — tools: `get_trends`, `get_trending_colors`, `get_top_styles`
`inventory-mcp` — tools: `lookup_sku`, `check_stock`, `get_price`

**Commands:**
```bash
kmcp init fashion-trends-mcp --language python
kmcp init inventory-mcp --language python
# implement tools, then:
kmcp deploy
kubectl get mcpservers -n kagent
```

**Scoring:**
- 8 pts: 2 MCP servers deployed and visible via `kubectl get mcpservers`
- 6 pts: Tools are callable via `kagent get tools --mcp-server <name>`
- 6 pts: MCP servers use real business logic (not trivial hello-world stubs)

---

### Stage 5 — kagent Agent Deployment (20 pts)

Deploy agents as kagent Agent CRDs. Minimum 3 Agent CRDs required.

**Required Agent CRDs:** trend-analyst, inventory-manager, outfit-recommender

**Minimum Agent CRD structure:**
```yaml
apiVersion: kagent.dev/v1alpha2
kind: Agent
metadata:
  name: trend-analyst
  namespace: kagent
spec:
  description: "Analyses fashion trends"
  declarative:
    modelConfig: ollama-cloud-config
    systemMessage: |
      You are a fashion trend analyst for StyleSync AI...
    tools:
      - type: McpServer
        mcpServer:
          name: fashion-trends-mcp
          kind: MCPServer
        toolNames:
          - get_trends
          - get_trending_colors
```

**Scoring:**
- 8 pts: 3+ Agent CRDs deployed and running (`kubectl get agents -n kagent`)
- 6 pts: Agents use your custom MCP servers (not just built-in tool server)
- 6 pts: At least one agent-to-agent interaction demonstrated (A2A or tool call)

---

### Stage 6 — Documentation & Demo (10 pts)

**GitHub repo structure** (must match exactly):
```
/agents/        LangChain agent code
/mcp-servers/   kmcp MCP server code
/k8s/           All Kubernetes YAML files
/docker/        Dockerfiles + docker-compose.yml
README.md       Setup instructions, architecture diagram, design decisions
```

**Demo video (5-10 min) must show:**
1. Local docker-compose run of the multi-agent workflow
2. `kubectl get agents,mcpservers -n kagent` (all Running)
3. `kagent chat` with at least 2 agents
4. Full customer request flow: OutfitRecommender → TrendAnalyst → InventoryManager → MarketingCopywriter

**README write-up (300-500 words) must cover:**
- Architecture decisions
- What was easy vs hard
- What you would do differently with more time

**Scoring:**
- 4 pts: GitHub repo is well-structured with clear README
- 3 pts: All K8s manifests in /k8s and apply cleanly from scratch
- 3 pts: Demo video covers all required flows

---

## 6. Ollama Cloud Setup

Ollama now has a hosted cloud service. Models run on Ollama's servers — no local GPU needed.

**Setup:**
```bash
ollama signin           # creates account at ollama.com
ollama pull gpt-oss:120b-cloud   # or use via API directly
```

**Get API key:** https://ollama.com/settings/keys

**Use in Python (LangChain):**
```python
import os
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ['OLLAMA_API_KEY']}"}
)
```

**Use in kagent ModelConfig CRD:**
```yaml
apiVersion: kagent.dev/v1alpha2
kind: ModelConfig
metadata:
  name: ollama-cloud-config
  namespace: kagent
spec:
  apiKeySecretRef:
    name: ollama-api-key
    key: apiKey
  model: gpt-oss:120b
  apiBase: https://ollama.com/api
```

**K8s Secret for the API key:**
```bash
kubectl create secret generic ollama-api-key \
  --from-literal=apiKey=$OLLAMA_API_KEY \
  -n kagent
```

---

## 7. Pydantic Schemas (build agents/schemas.py first)

All agents share these models. Build this file before any agent.

```python
from pydantic import BaseModel
from typing import Optional

class CustomerProfile(BaseModel):
    age: int
    style_preference: str   # e.g. "bohemian", "minimalist", "streetwear"
    occasion: str           # e.g. "casual", "formal", "beach vacation"

class TrendResult(BaseModel):
    category: str
    trending_styles: list[str]
    colors: list[str]
    keywords: list[str]

class SKUItem(BaseModel):
    sku_id: str
    name: str
    price: float
    stock_level: int
    category: str

class InventoryResult(BaseModel):
    style: str
    skus: list[SKUItem]

class OutfitRecommendation(BaseModel):
    outfit_id: str
    items: list[str]          # list of SKU IDs
    description: str
    price_total: float

class OutfitRecommendationResponse(BaseModel):
    customer_profile: CustomerProfile
    recommendations: list[OutfitRecommendation]
    trend_context: Optional[TrendResult] = None

class OrderInfo(BaseModel):
    order_id: str
    status: str               # "processing", "shipped", "delivered", "cancelled"
    items: list[str]
    return_eligible: bool
    estimated_delivery: Optional[str] = None
```

---

## 8. Agent Pattern (use this for every agent)

```python
import os
from langchain_ollama import ChatOllama
from langchain_core.tools import StructuredTool
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel
from schemas import TrendResult  # import relevant schema

# LLM — always use this setup
llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"}
)

# Tool input schema
class TrendSearchInput(BaseModel):
    category: str

# Tool function (stubbed — all mock data)
def mock_trend_search(category: str) -> dict:
    print(f"[TrendAnalyst] mock_trend_search called with: {category}")
    # ... return stubbed data
    return {...}

# Build tool
trend_tool = StructuredTool.from_function(
    func=mock_trend_search,
    name="mock_trend_search",
    description="Search for trending styles, colors, and keywords for a fashion category",
    args_schema=TrendSearchInput
)

# System prompt
SYSTEM_PROMPT = """You are a fashion trend analyst for StyleSync AI.
Given a product category, use mock_trend_search to identify trending styles,
colors, and keywords. Return structured data."""

# Create agent
agent = create_react_agent(llm, [trend_tool], state_modifier=SYSTEM_PROMPT)

# Public interface
def run(category: str) -> TrendResult:
    print(f"[TrendAnalyst] run() called with category: {category}")
    result = agent.invoke({"messages": [{"role": "user", "content": f"Get trends for: {category}"}]})
    print(f"[TrendAnalyst] result: {result['messages'][-1].content}")
    # parse and return TrendResult
    ...
```

---

## 9. FastAPI Server Pattern (wrap every agent with this)

```python
# agents/servers/trend_analyst_server.py
import os
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from trend_analyst import run as trend_run
from schemas import TrendResult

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
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

---

## 10. LangGraph Workflow Pattern

```python
# agents/workflow.py
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, START, END
from schemas import CustomerProfile, OutfitRecommendationResponse
from outfit_recommender import run as recommend_run
from marketing_copywriter import run as copy_run

class WorkflowState(TypedDict):
    customer_profile: CustomerProfile
    outfit_response: Optional[OutfitRecommendationResponse]
    final_copy: Optional[dict]
    logs: list[str]

def recommend_outfits(state: WorkflowState) -> WorkflowState:
    print("[Workflow] Step 1: OutfitRecommender starting...")
    result = recommend_run(state["customer_profile"])
    print(f"[Workflow] OutfitRecommender done: {len(result.recommendations)} outfits")
    state["outfit_response"] = result
    state["logs"].append(f"OutfitRecommender: {len(result.recommendations)} outfits generated")
    return state

def generate_copy(state: WorkflowState) -> WorkflowState:
    print("[Workflow] Step 2: MarketingCopywriter starting...")
    outfits = state["outfit_response"]
    descriptions = [r.description for r in outfits.recommendations]
    keywords = outfits.trend_context.keywords if outfits.trend_context else []
    result = copy_run("StyleSync Collection", keywords, descriptions)
    print(f"[Workflow] MarketingCopywriter done")
    state["final_copy"] = result
    state["logs"].append("MarketingCopywriter: copy generated")
    return state

# Build graph
builder = StateGraph(WorkflowState)
builder.add_node("recommend_outfits", recommend_outfits)
builder.add_node("generate_copy", generate_copy)
builder.add_edge(START, "recommend_outfits")
builder.add_edge("recommend_outfits", "generate_copy")
builder.add_edge("generate_copy", END)
graph = builder.compile()

def run_workflow(profile: CustomerProfile) -> WorkflowState:
    initial = {"customer_profile": profile, "outfit_response": None, "final_copy": None, "logs": []}
    return graph.invoke(initial)

if __name__ == "__main__":
    test_profile = CustomerProfile(age=28, style_preference="minimalist", occasion="casual")
    result = run_workflow(test_profile)
    print("\n--- FINAL RESULT ---")
    print("Logs:", result["logs"])
    print("Copy:", result["final_copy"])
```

---

## 11. Dockerfile Pattern

```dockerfile
# docker/trend_analyst.Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/schemas.py .
COPY agents/trend_analyst.py .
COPY agents/servers/trend_analyst_server.py .

EXPOSE 8001
CMD ["python", "trend_analyst_server.py"]
```

---

## 12. docker-compose.yml Pattern

```yaml
version: "3.9"
services:
  trend-analyst:
    build:
      context: .
      dockerfile: docker/trend_analyst.Dockerfile
    ports: ["8001:8001"]
    env_file: .env
    networks: [stylsync-net]

  inventory-manager:
    build:
      context: .
      dockerfile: docker/inventory_manager.Dockerfile
    ports: ["8002:8002"]
    env_file: .env
    networks: [stylsync-net]

  outfit-recommender:
    build:
      context: .
      dockerfile: docker/outfit_recommender.Dockerfile
    ports: ["8003:8003"]
    env_file: .env
    environment:
      TREND_ANALYST_URL: http://trend-analyst:8001
      INVENTORY_URL: http://inventory-manager:8002
    depends_on: [trend-analyst, inventory-manager]
    networks: [stylsync-net]

  customer-support:
    build:
      context: .
      dockerfile: docker/customer_support.Dockerfile
    ports: ["8004:8004"]
    env_file: .env
    networks: [stylsync-net]

  marketing-copywriter:
    build:
      context: .
      dockerfile: docker/marketing_copywriter.Dockerfile
    ports: ["8005:8005"]
    env_file: .env
    depends_on: [outfit-recommender]
    networks: [stylsync-net]

networks:
  stylsync-net:
    driver: bridge
```

---

## 13. kmcp MCP Server Pattern

After running `kmcp init fashion-trends-mcp --language python`, the scaffolded `main.py` will have
boilerplate. Add tools like this:

```python
# Keep all kmcp boilerplate intact. Just add tool functions.

@server.tool()
async def get_trends(category: str) -> dict:
    """Get trending styles, colors, and keywords for a fashion category."""
    trends_db = {
        "summer dresses": {
            "trending_styles": ["floral midi", "linen shift", "wrap dress", "smock dress"],
            "colors": ["butter yellow", "sage green", "terracotta", "dusty rose"],
            "keywords": ["breezy", "feminine", "resort-wear", "sustainable", "relaxed-fit"]
        },
        "streetwear": {
            "trending_styles": ["oversized hoodie", "cargo pants", "graphic tee", "chunky sneakers"],
            "colors": ["off-white", "forest green", "washed black", "cobalt blue"],
            "keywords": ["urban", "drop-shoulder", "Y2K", "vintage-wash", "unisex"]
        },
        # add more categories...
    }
    return trends_db.get(category.lower(), {
        "trending_styles": ["classic fit", "contemporary cut"],
        "colors": ["navy", "white", "camel"],
        "keywords": ["versatile", "timeless"]
    })

@server.tool()
async def get_trending_colors(season: str) -> dict:
    """Get top trending colors for a season."""
    colors = {
        "spring": ["lavender", "mint", "peach", "sky blue", "lemon"],
        "summer": ["coral", "turquoise", "sunflower", "watermelon", "sand"],
        "fall":   ["rust", "burgundy", "olive", "mustard", "chocolate"],
        "winter": ["midnight blue", "ivory", "forest green", "deep red", "charcoal"]
    }
    return {"season": season, "colors": colors.get(season.lower(), ["black", "white", "grey"])}

@server.tool()
async def get_top_styles(category: str, limit: int = 5) -> dict:
    """Get top style names for a category."""
    # ... stub data
```

---

## 14. kagent K8s YAML Patterns

**ModelConfig:**
```yaml
apiVersion: kagent.dev/v1alpha2
kind: ModelConfig
metadata:
  name: ollama-cloud-config
  namespace: kagent
spec:
  model: gpt-oss:120b
  apiBase: https://ollama.com/api
  apiKeySecretRef:
    name: ollama-api-key
    key: apiKey
```

**Agent CRD (TrendAnalyst):**
```yaml
apiVersion: kagent.dev/v1alpha2
kind: Agent
metadata:
  name: trend-analyst
  namespace: kagent
spec:
  description: "Analyses fashion trends for StyleSync AI"
  declarative:
    modelConfig: ollama-cloud-config
    systemMessage: |
      You are a fashion trend analyst for StyleSync AI.
      Use your tools to return trending styles, colors, and keywords for a given product category.
    tools:
      - type: McpServer
        mcpServer:
          name: fashion-trends-mcp
          kind: MCPServer
        toolNames:
          - get_trends
          - get_trending_colors
          - get_top_styles
```

**Agent CRD (OutfitRecommender with A2A):**
```yaml
apiVersion: kagent.dev/v1alpha2
kind: Agent
metadata:
  name: outfit-recommender
  namespace: kagent
spec:
  description: "Recommends outfits by orchestrating trend and inventory agents"
  declarative:
    modelConfig: ollama-cloud-config
    systemMessage: |
      You are the lead stylist at StyleSync AI.
      Use the trend-analyst agent to get current trends, then use the inventory-manager
      agent to find available items, then combine them into 3 outfit recommendations.
    tools:
      - type: McpServer
        mcpServer:
          name: fashion-trends-mcp
          kind: MCPServer
        toolNames:
          - get_trends
      - type: McpServer
        mcpServer:
          name: inventory-mcp
          kind: MCPServer
        toolNames:
          - lookup_sku
          - check_stock
      - type: Agent
        agent:
          name: trend-analyst
      - type: Agent
        agent:
          name: inventory-manager
```

---

## 15. Local K8s Setup Commands

```bash
# Install tools (macOS)
brew install kind kubectl helm

# Create cluster
kind create cluster --name stylsync

# Install kagent (follow https://kagent.dev/docs)
# Install kmcp (follow https://kagent.dev/docs/kmcp/quickstart)

# Create the API key secret
kubectl create secret generic ollama-api-key \
  --from-literal=apiKey=$OLLAMA_API_KEY \
  -n kagent

# Deploy MCP servers
cd mcp-servers/fashion-trends-mcp && kmcp deploy
cd mcp-servers/inventory-mcp && kmcp deploy

# Verify MCP servers
kubectl get mcpservers -n kagent

# Apply all agent YAMLs
kubectl apply -f k8s/

# Verify agents
kubectl get agents -n kagent

# Chat with an agent
kagent chat --agent trend-analyst -n kagent
```

---

## 16. requirements.txt

```
langchain>=0.3.0
langchain-core>=0.3.0
langchain-ollama>=0.2.0
langgraph>=0.2.0
fastapi>=0.115.0
uvicorn>=0.32.0
pydantic>=2.9.0
httpx>=0.28.0
python-dotenv>=1.0.0
```

---

## 17. Day-by-Day Plan

| Day | Focus | Done when |
|---|---|---|
| 1 | Setup + Stage 1 | All 5 agents run locally with `python agentname.py` |
| 2 | Stage 2 | `python agents/workflow.py` prints full pipeline with logs |
| 3 | Stage 3 | `docker-compose up` starts all 5 agents, cross-agent HTTP calls work |
| 4 | Stage 4 setup | kind cluster up, kagent + kmcp installed, MCP servers scaffolded |
| 5 | Stage 4 + 5 | `kubectl get mcpservers` and `kubectl get agents` show all Running |
| 6 | Stage 6 | README written, all K8s manifests apply cleanly from scratch |
| 7 | Demo + submit | Loom video recorded, GitHub repo public, email sent |

---

## 18. Submission Checklist

- [ ] GitHub repo is public and accessible
- [ ] `/agents/` folder has all 5 agents + workflow.py
- [ ] `/mcp-servers/` has fashion-trends-mcp and inventory-mcp
- [ ] `/k8s/` has model-config + 3 Agent CRDs
- [ ] `/docker/` has 5 Dockerfiles + docker-compose.yml
- [ ] `README.md` has setup instructions, architecture diagram, 300-500 word write-up

---

## 19. Cursor Composer Prompt Templates

Use these as starting points. Always prefix with `@PROJECT.md` when starting a new file.

**For any agent:**
> "@PROJECT.md — Build agents/trend_analyst.py following the Agent Pattern in section 8.
> Use the TrendResult schema from section 7. The mock_trend_search tool must return realistic
> fashion data for at least 5 hardcoded categories. Add print() logs at every step."

**For the LangGraph workflow:**
> "@PROJECT.md — Build agents/workflow.py following the LangGraph pattern in section 10.
> All intermediate outputs must be printed. Add a __main__ block with a test profile."

**For a FastAPI server:**
> "@PROJECT.md — Build agents/servers/trend_analyst_server.py following the FastAPI pattern
> in section 9. Port 8001. Reads OLLAMA_API_KEY from environment."

**For Dockerfiles:**
> "@PROJECT.md — Write docker/trend_analyst.Dockerfile following the pattern in section 11.
> The server entrypoint is agents/servers/trend_analyst_server.py on port 8001."

**For docker-compose:**
> "@PROJECT.md — Write docker/docker-compose.yml following section 12.
> OutfitRecommender must call the other services by Docker service name, not localhost."

**For MCP server tools:**
> "@PROJECT.md — Implement the fashion-trends-mcp tools in mcp-servers/fashion-trends-mcp/main.py
> following the kmcp pattern in section 13. Keep all kmcp boilerplate intact. Use realistic
> stubbed fashion data, not placeholder strings."

**For K8s YAMLs:**
> "@PROJECT.md — Write k8s/trend-analyst-agent.yaml following the Agent CRD pattern in section 14.
> It must reference ollama-cloud-config and the fashion-trends-mcp MCPServer."

**For debugging:**
> "@PROJECT.md — I'm getting this error: [paste error]. The file is [filename]. What's wrong?"
