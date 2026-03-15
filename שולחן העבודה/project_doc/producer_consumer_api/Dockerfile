FROM python:3.12-slim
WORKDIR /app
COPY producer_consumer_api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY db_setup/ ./db_setup/
COPY producer_consumer_api/ ./
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]
