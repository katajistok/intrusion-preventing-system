FROM python:3.11-slim

# Install curl for Docker healthchecks
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir fastapi uvicorn requests

# Copy application
WORKDIR /app
COPY app.py .

# Run the service
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]