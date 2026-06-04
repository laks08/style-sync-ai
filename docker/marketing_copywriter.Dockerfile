FROM python:3.11-slim

WORKDIR /app
COPY agents/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agents/marketing_copywriter.py .
COPY agents/servers/marketing_copywriter_server.py .

EXPOSE 8005
CMD ["python", "marketing_copywriter_server.py"]
