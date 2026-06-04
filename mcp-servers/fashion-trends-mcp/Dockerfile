FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ ./src/

RUN pip install --no-cache-dir "mcp[cli]>=1.0.0"

CMD ["python", "src/main.py"]
