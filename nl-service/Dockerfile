# nl-service/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install curl for healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

ENV CUBE_API_URL=http://cube-core:4000/cubejs-api/v1
ENV GEMINI_API_KEY=AIzaSyAgery4DJplliRANeBjhbhIt916KKvksu8
# Expose port
EXPOSE 6000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:6000/api/nl/health || exit 1

# Run application
CMD ["python", "nl_api.py"]