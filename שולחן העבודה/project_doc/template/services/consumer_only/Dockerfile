FROM python:3.12-slim
WORKDIR /app
COPY consumer_only/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY db_setup/ ./db_setup/
COPY consumer_only/ ./
CMD ["python", "main.py"]
