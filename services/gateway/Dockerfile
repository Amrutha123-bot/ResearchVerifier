FROM python:3.11-slim

# Create a non-root user
RUN groupadd -r appuser && useradd -r -g appuser -m -d /home/appuser appuser

WORKDIR /app

# Install dependencies before copying application code
COPY ./requirements.txt ./requirements.txt

RUN pip install --no-cache-dir --timeout 120 --retries 10 -r requirements.txt

# Copy application code
COPY ./common ./common
COPY ./services/gateway ./services/gateway

EXPOSE 8000

USER appuser

CMD ["uvicorn", "services.gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]