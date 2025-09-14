#!/bin/bash
# Cron job script for IPv6 DDNS Bot

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set the working directory
cd "$SCRIPT_DIR"

# Activate virtual environment
source venv/bin/activate

# Set Python path
export PYTHONPATH="$SCRIPT_DIR"

# Run the bot once
python -m src.main --once >> "$SCRIPT_DIR/cron.log" 2>&1
