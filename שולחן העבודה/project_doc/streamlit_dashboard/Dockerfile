FROM python:3.12-slim
WORKDIR /app
COPY streamlit_dashboard/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY shared/ ./shared/
COPY db_setup/ ./db_setup/
COPY streamlit_dashboard/ ./
CMD ["streamlit", "run", "dashboard.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
