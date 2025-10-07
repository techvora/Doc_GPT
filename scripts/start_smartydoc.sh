#!/bin/bash

# SmartyDoc Startup Script
# This script ensures clean startup by killing any existing instances and removing lock files

echo "🔄 Stopping any existing SmartyDoc instances..."
pkill -f "python3 -m smarty_doc" 2>/dev/null || echo "No existing instances found"

echo "🧹 Cleaning up lock files..."
rm -f local_data/smarty_doc/qdrant/.lock 2>/dev/null || echo "No lock files to clean"

echo "⏳ Waiting for processes to fully stop..."
sleep 3

echo "🚀 Starting SmartyDoc..."
source .venv/bin/activate
python3 -m smarty_doc
