#!/bin/bash

# PrivateGPT Startup Script
# This script ensures clean startup by killing any existing instances and removing lock files

echo "🔄 Stopping any existing PrivateGPT instances..."
pkill -f "python3 -m private_gpt" 2>/dev/null || echo "No existing instances found"

echo "🧹 Cleaning up lock files..."
rm -f local_data/private_gpt/qdrant/.lock 2>/dev/null || echo "No lock files to clean"

echo "⏳ Waiting for processes to fully stop..."
sleep 3

echo "🚀 Starting PrivateGPT..."
source .venv/bin/activate
python3 -m private_gpt
