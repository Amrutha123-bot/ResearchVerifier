FROM python:3.11-slim

# Create a non-root user
RUN groupadd -r appuser && useradd -r -g appuser -m -d /home/appuser appuser

WORKDIR /app

# Install dependencies before copying application code
COPY ./requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --timeout 120 --retries 10 torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir --timeout 120 --retries 10 -r requirements.txt

# Copy application code
COPY ./common ./common
COPY ./services/gateway ./services/gateway
COPY ./services/ingest_worker ./services/ingest_worker
COPY ./services/kafka_worker ./services/kafka_worker
COPY ./services/eval_worker ./services/eval_worker

EXPOSE 8000

USER appuser

CMD ["uvicorn", "services.gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
COPY ./services/agent_service ./services/agent_service
