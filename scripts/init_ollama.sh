#!/bin/bash

# Script to initialize Ollama with required models

echo "Initializing Ollama for SentinelAudit..."

# Check if Ollama is installed
if ! command -v ollama &> /dev/null
then
    echo "Ollama could not be found. Please install it first."
    exit 1
fi

# Pull the Llama2 model
echo "Pulling llama2 model..."
ollama pull llama2

# Verify the model is available
echo "Verifying model availability..."
ollama list | grep llama2

if [ $? -eq 0 ]; then
    echo "Llama2 model successfully installed!"
else
    echo "Failed to install llama2 model."
    exit 1
fi

echo "Ollama initialization complete!"