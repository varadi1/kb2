#!/bin/bash

# Knowledge Base System virtual environment activation script

echo "🧠 Knowledge Base System - Virtual Environment"
echo "=============================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import requests, bs4, PyPDF2" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "✅ Dependencies already installed"
fi

echo ""
echo "🎉 Virtual environment is ready!"
echo ""
echo "Available commands:"
echo "  python main.py              # Run full demonstration"
echo "  python simple_example.py    # Run simple example (no dependencies)"
echo "  python test_offline.py      # Run offline tests"
echo "  python test_system.py       # Run full tests (requires internet)"
echo ""
echo "To deactivate: deactivate"
echo ""

# Keep the shell active with the virtual environment
exec bash

