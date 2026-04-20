#!/bin/bash

echo ""
echo "==============================================="
echo "   TRICKY ARTIST — Admin Panel Launcher"
echo "==============================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed."
    echo "Download from: https://python.org/downloads"
    exit 1
fi

echo "[1/2] Installing required packages..."
pip3 install flask pillow --quiet

echo "[2/2] Starting server..."
echo ""
echo "  Open browser: http://localhost:5000/admin"
echo "  Username: admin"
echo "  Password: tricky2025"
echo ""
echo "  Press CTRL+C to stop the server."
echo "==============================================="
echo ""

python3 app.py
