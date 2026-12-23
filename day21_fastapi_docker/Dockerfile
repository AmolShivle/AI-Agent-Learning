FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY day21_fastapi_docker/requirements.txt ./requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy Day20 AI Agent project
COPY day20_production_agent/ ./day20_production_agent/

# Copy Day21 FastAPI project
COPY day21_fastapi_docker/app/ ./app/

# Set Python path for Day20 imports
ENV PYTHONPATH=/app/day20_production_agent:/app

# Start FastAPI
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
