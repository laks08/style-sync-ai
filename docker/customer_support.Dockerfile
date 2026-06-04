FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/schemas.py .
COPY agents/mock_data.py .
COPY agents/customer_support.py .
COPY agents/servers/customer_support_server.py .

EXPOSE 8004
CMD ["python", "customer_support_server.py"]
