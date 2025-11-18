FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY api/server.py .
COPY specagent /app/specagent

# Expose port
EXPOSE 8002

# Run the server
CMD ["python", "server.py"]

