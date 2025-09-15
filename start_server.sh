#!/bin/bash
# Start the Colombian Institutional Data MCP Server

cd "$(dirname "$0")"
echo "🇨🇴 Starting Colombian Institutional Data MCP Server..."
echo "📍 Working directory: $(pwd)"
echo "🚀 Running: uv run python main.py"
echo ""

uv run python main.py