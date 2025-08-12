# 1. Start with an official Python base image.
# Using a 'slim' version keeps the final image size smaller.
FROM python:3.11-slim

# 2. Set environment variables for Python optimization
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 3. Install system dependencies required for psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 4. Set the working directory inside the container.
# All subsequent commands will run from this path.
WORKDIR /app

# 5. Copy the requirements file into the container.
# This is done first to leverage Docker's layer caching.
# If the requirements don't change, this layer won't be rebuilt.
COPY requirements.txt .

# 6. Install the Python dependencies.
# --no-cache-dir reduces image size.
RUN pip install --no-cache-dir -r requirements.txt

# 7. Copy the rest of your application code into the container.
# This includes main.py, db_tools.py, and your .env file.
COPY . .

# 8. Create a non-root user for security
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

# 9. Health check to ensure the app can connect to Redis
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import redis; r = redis.Redis(host='${REDIS_HOST:-redis}', port=6379); r.ping()" || exit 1

# 10. Define the command to run when the container starts.
# This executes your main application loop.
CMD ["python", "main.py"]
