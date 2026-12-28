FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY day22_local_deployment/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy Day 20 production workflow
COPY day20_production_agent/ ./day20_production_agent/

# Copy Day 22 FastAPI application
COPY day22_local_deployment/app/ ./app/

# Expose FastAPI port
EXPOSE 8000

# Start FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
