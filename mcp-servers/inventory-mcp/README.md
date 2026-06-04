# Inventory MCP Server

MCP server exposing inventory tools for StyleSync AI.

## Tools

- `lookup_sku(sku_id)` — product details by SKU
- `check_stock(sku_id)` — stock level and availability
- `get_price(sku_id)` — price lookup

## Local run

```bash
cd mcp-servers/inventory-mcp
pip install "mcp[cli]>=1.0.0"
python src/main.py
```

## Deploy (requires kmcp + kind cluster)

```bash
kmcp deploy
kubectl get mcpservers -n kagent
```
