FROM python:3.12-slim
WORKDIR /app
COPY producer_consumer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY db_setup/ ./db_setup/
COPY producer_consumer/ ./
CMD ["python", "main.py"]
