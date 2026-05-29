#!/bin/bash

# --- FAANG BEST PRACTICE: SCRIPT ROBUSTNESS ---
# Exit immediately if a command exits with a non-zero status
set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Check if the virtual environment exists, if not warn the user
if [ ! -d "venv" ]; then
    echo "⚠️ Virtual environment 'venv' not found. Please run installation first."
    exit 1
fi

echo "🚀 Activating virtual environment..."
source venv/bin/activate

echo "🔥 Starting FastAPI Uvicorn Server on http://127.0.0.1:8000..."
# --- FAANG BEST PRACTICE: PROCESS MANAGEMENT ---
# Using 'exec' replaces the shell process with the uvicorn process.
# This ensures that shutdown signals (like Ctrl+C or SIGTERM) are sent 
# directly to Uvicorn, enabling clean shutdowns without zombie processes.
exec uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
