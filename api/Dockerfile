FROM python:3.10-slim
WORKDIR /app

RUN apt-get update && apt-get install -y build-essential

COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Bundle API and ML pipeline definitions to retrieve models gracefully
COPY ml_pipeline/ /app/ml_pipeline/
COPY api/ /app/api/

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
