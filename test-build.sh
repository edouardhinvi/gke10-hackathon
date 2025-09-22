#!/bin/bash

# Test build script for AI agents
set -e

echo "🧪 Testing Docker builds for AI agents..."

# Test MCP Server build
echo "Building MCP Server..."
cd mcp-server
docker build -t mcp-server-test:latest .
echo "✅ MCP Server build successful"

# Test Financial Advisor Agent build
echo "Building Financial Advisor Agent..."
cd ../financial-advisor-agent
docker build -t financial-advisor-test:latest .
echo "✅ Financial Advisor Agent build successful"

# Test Fraud Detection Agent build
echo "Building Fraud Detection Agent..."
cd ../fraud-detection-agent
docker build -t fraud-detection-test:latest .
echo "✅ Fraud Detection Agent build successful"

# Test Customer Support Agent build
echo "Building Customer Support Agent..."
cd ../customer-support-agent
docker build -t customer-support-test:latest .
echo "✅ Customer Support Agent build successful"

echo "🎉 All Docker builds completed successfully!"

# Clean up test images
echo "🧹 Cleaning up test images..."
docker rmi mcp-server-test:latest financial-advisor-test:latest fraud-detection-test:latest customer-support-test:latest 2>/dev/null || true

echo "✅ Test completed successfully!"
