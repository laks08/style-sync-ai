FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/schemas.py .
COPY agents/mock_data.py .
COPY agents/inventory_manager.py .
COPY agents/servers/inventory_manager_server.py .

EXPOSE 8002
CMD ["python", "inventory_manager_server.py"]
