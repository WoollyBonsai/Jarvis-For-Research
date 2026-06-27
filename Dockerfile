FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright dependencies (Chromium)
RUN playwright install --with-deps chromium

# Copy application source code
COPY . .

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Entry point for the CLI
ENTRYPOINT ["python", "src/main.py"]
