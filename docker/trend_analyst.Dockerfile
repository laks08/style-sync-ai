FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/schemas.py .
COPY agents/mock_data.py .
COPY agents/trend_analyst.py .
COPY agents/servers/trend_analyst_server.py .

EXPOSE 8001
CMD ["python", "trend_analyst_server.py"]
