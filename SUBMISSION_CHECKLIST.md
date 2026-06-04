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
- [x] `kagent invoke` with trend-analyst, inventory-manager (MCP tools + LLM)

## Submission (you handle)

- [ ] Demo video (5–10 min)
- [ ] GitHub repo public and accessible

### Publish to GitHub

1. Create an empty repo on GitHub (e.g. `style-sync-ai`), **do not** add README/license (already in project).
2. Then:

```bash
git remote add origin https://github.com/YOUR_USERNAME/style-sync-ai.git
git branch -M main
git push -u origin main
```

Local repo has 2 commits on `master` (rename to `main` if you prefer).

Ensure `.env` is not committed (listed in `.gitignore`).
