# OR LLM Agent Web Interface - Dockerfile
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies including curl for healthcheck
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY web_interface/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Install web interface specific dependencies
RUN pip install --no-cache-dir \
    fastapi==0.109.0 \
    uvicorn[standard]==0.27.0 \
    websockets==12.0

# Copy necessary Python modules from parent
COPY or_llm_eval.py ./or_llm_eval.py
COPY or_llm_eval_async_resilient.py ./or_llm_eval_async_resilient.py
COPY utils.py ./utils.py

# Copy web interface application code
COPY web_interface/app.py ./app.py
COPY web_interface/static ./static

# Create necessary directories
RUN mkdir -p /app/static

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Run the application (corrected path)
CMD ["python", "app.py"]