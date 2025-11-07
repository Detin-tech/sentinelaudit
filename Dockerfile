# Use Python 3.11 slim image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies required for security tools
RUN apt-get update && apt-get install -y \
    nmap \
    nikto \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama for local LLM support
RUN curl -fsSL https://ollama.com/install.sh | sh

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose default port
EXPOSE 8000

# Default command
CMD ["python", "./src/main.py", "--help"]