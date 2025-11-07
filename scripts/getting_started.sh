#!/bin/bash

# SentinelAudit Getting Started Script

echo "=== SentinelAudit Getting Started Script ==="
echo ""

echo "Checking prerequisites..."

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "Python 3 is not installed. Please install Python 3.8 or later."
    exit 1
fi

echo "✓ Python 3 is installed"

# Check if pip is installed
if ! command -v pip3 &> /dev/null
then
    echo "pip3 is not installed. Please install pip."
    exit 1
fi

echo "✓ pip3 is installed"

# Check if required system tools are installed
MISSING_TOOLS=()

if ! command -v nmap &> /dev/null
then
    MISSING_TOOLS+=("nmap")
fi

if ! command -v nikto &> /dev/null
then
    MISSING_TOOLS+=("nikto")
fi

if [ ${#MISSING_TOOLS[@]} -gt 0 ]; then
    echo "⚠ Warning: The following security tools are not installed: ${MISSING_TOOLS[*]}"
    echo "  These tools are required for SentinelAudit to function properly."
    echo "  Please install them using your system's package manager."
    echo "  For Ubuntu/Debian: sudo apt-get install nmap nikto"
    echo "  For CentOS/RHEL: sudo yum install nmap nikto"
    echo ""
fi

# Check if Ollama is installed
if ! command -v ollama &> /dev/null
then
    echo "⚠ Warning: Ollama is not installed."
    echo "  Ollama is required for local LLM support."
    echo "  Please install it from https://ollama.com/"
    echo "  After installing, run: ollama pull llama2"
    echo ""
else
    echo "✓ Ollama is installed"
    
    # Check if llama2 model is available
    if ollama list | grep -q llama2; then
        echo "✓ llama2 model is available"
    else
        echo "⚠ llama2 model is not available."
        echo "  To download it, run: ollama pull llama2"
        echo ""
    fi
fi

# Create config file if it doesn't exist
if [ ! -f "config.yaml" ]; then
    echo "Creating config.yaml from example..."
    cp config.example.yaml config.yaml
    echo "✓ Created config.yaml. Please review and modify as needed."
    echo ""
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Review and modify config.yaml as needed"
echo "2. Run a basic scan: python src/main.py scan 192.168.1.0/24"
echo "3. Run a deep scan: python src/main.py scan 192.168.1.0/24 --deep"
echo "4. View scan history: python src/cli.py history"

echo ""
echo "For more information, please refer to the README.md file."