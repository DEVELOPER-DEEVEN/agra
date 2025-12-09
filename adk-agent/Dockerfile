FROM python:3.13-slim

# Install system dependencies
# ffmpeg might be useful for audio processing if we expand later, but keeping it minimal for now.
# curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency definition
COPY pyproject.toml .

# Install dependencies
# Using pip directly since pyproject.toml is standard. 
# We might need a build tool if using a specific backend, but usually pip handles it.
# However, the starter used pyproject.toml. Let's assume standard pip install . works or we need to install specific header.
RUN pip install --no-cache-dir .

# Copy application code
COPY . .

# Environment variables (Defaults, can be overridden)
ENV PORT=8080
ENV MODEL_NAME="gemini-1.5-flash"

# Expose port
EXPOSE 8080

# Run the application
CMD ["python", "server.py"]
