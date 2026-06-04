FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/schemas.py .
COPY agents/mock_data.py .
COPY agents/trend_analyst.py .
COPY agents/inventory_manager.py .
COPY agents/outfit_recommender.py .
COPY agents/servers/outfit_recommender_server.py .

EXPOSE 8003
CMD ["python", "outfit_recommender_server.py"]
