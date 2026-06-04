# Fashion Trends MCP Server

MCP server exposing fashion trend tools for StyleSync AI.

## Tools

- `get_trends(category)` — trending styles, colors, keywords
- `get_trending_colors(season)` — seasonal color palette
- `get_top_styles(category, limit)` — top N styles for a category

## Local run

```bash
cd mcp-servers/fashion-trends-mcp
pip install "mcp[cli]>=1.0.0"
python src/main.py
```

## Deploy (requires kmcp + kind cluster)

```bash
kmcp deploy
kubectl get mcpservers -n kagent
```
