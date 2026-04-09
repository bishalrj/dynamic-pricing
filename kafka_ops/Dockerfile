FROM python:3.10-slim
WORKDIR /app

COPY kafka_ops/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY kafka_ops/ /app/kafka_ops/
