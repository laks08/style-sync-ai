# StyleSync AI — Submission Checklist

From [PROJECT.md](PROJECT.md) section 18.

## Code deliverables

- [x] `/agents/` — 5 agents + `workflow.py` + FastAPI servers
- [x] `/mcp-servers/` — `fashion-trends-mcp` and `inventory-mcp`
- [x] `/k8s/` — ModelConfig, 3 Agent CRDs, 2 MCPServer CRDs
- [x] `/docker/` — 5 Dockerfiles + `docker-compose.yml`
- [x] `README.md` — setup, architecture diagram, design write-up

## Runtime verification

- [x] Local workflow with Ollama Cloud LLM
- [x] `docker compose up` — all 5 services healthy; OutfitRecommender uses HTTP to peer agents
- [x] `kubectl get agents,mcpservers -n kagent` — all Running
- [x] `kagent invoke` with trend-analyst (MCP `get_trends` + LLM response)

## Submission (you handle)

- [ ] Demo video (5–10 min)
- [ ] GitHub repo public and accessible

### Publish to GitHub

```bash
gh auth login   # one-time, if not logged in
gh repo create style-sync-ai --public --source=. --remote=origin --push
```

Repo is already initialized and committed locally.

Ensure `.env` is not committed (listed in `.gitignore`).
