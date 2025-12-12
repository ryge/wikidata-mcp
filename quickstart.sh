#!/bin/bash
# Quick start script for Wikidata MCP Server

echo "=========================================="
echo "Wikidata MCP Server - Quick Start"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"

# Run the example
echo ""
echo "=========================================="
echo "Running example usage..."
echo "=========================================="
python3 example_usage.py

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "To start the server:"
echo "  For stdio:  python3 server.py"
echo "  For HTTP:   python3 server.py --http"
echo ""
echo "To configure with Claude Desktop:"
echo "  Add configuration to ~/Library/Application Support/Claude/claude_desktop_config.json"
echo "  (See README.md for details)"
echo ""
