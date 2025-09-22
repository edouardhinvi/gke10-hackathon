#!/bin/bash
# AI-Enhanced Bank of Anthos Demo Setup Script

set -e

echo "🚀 Setting up AI-Enhanced Bank of Anthos Demo"
echo "=============================================="

# Check if gcloud is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q "@"; then
    echo "❌ Please authenticate with gcloud first:"
    echo "   gcloud auth login"
    exit 1
fi

# Get project info
PROJECT_ID=$(gcloud config get-value project)
echo "📋 Project: $PROJECT_ID"

# Get cluster info
echo "🔍 Available clusters:"
gcloud container clusters list --format="table(name,location,status)"

echo ""
read -p "Enter your cluster name: " CLUSTER_NAME
read -p "Enter your cluster region: " CLUSTER_REGION

# Connect to cluster
echo "🔗 Connecting to cluster: $CLUSTER_NAME in $CLUSTER_REGION"
gcloud container clusters get-credentials $CLUSTER_NAME --region $CLUSTER_REGION --project $PROJECT_ID

# Check if services are running
echo ""
echo "🔍 Checking service status..."

# Check Bank of Anthos services
echo "Bank of Anthos services:"
kubectl get pods | grep -E "(frontend|accounts|transactions|userservice|ledgerwriter|ledgerreader|contacts|balances|loadgenerator)" || echo "⚠️  Bank of Anthos services not found"

echo ""
echo "AI Agent services:"
kubectl get pods | grep -E "(financial-advisor|fraud-detection|mcp-server)" || echo "⚠️  AI Agent services not found"

# Get service URLs
echo ""
echo "📍 Getting service URLs..."

FRONTEND_IP=$(kubectl get service frontend -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Not available")
ADVISOR_IP=$(kubectl get service financial-advisor-agent -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Not available")
FRAUD_IP=$(kubectl get service fraud-detection-agent -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Not available")
MCP_IP=$(kubectl get service mcp-server -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "Not available")

echo ""
echo "🌐 Service URLs:"
echo "Frontend: http://$FRONTEND_IP"
echo "Financial Advisor: http://$ADVISOR_IP:8080"
echo "Fraud Detection: http://$FRAUD_IP:8080"
echo "MCP Server: http://$MCP_IP:8081"

# Test services
echo ""
echo "🧪 Testing services..."

if [ "$FRONTEND_IP" != "Not available" ]; then
    if curl -f -s http://$FRONTEND_IP/health >/dev/null 2>&1; then
        echo "✅ Frontend: OK"
    else
        echo "❌ Frontend: Not responding"
    fi
fi

if [ "$ADVISOR_IP" != "Not available" ]; then
    if curl -f -s http://$ADVISOR_IP:8080/health >/dev/null 2>&1; then
        echo "✅ Financial Advisor: OK"
    else
        echo "❌ Financial Advisor: Not responding"
    fi
fi

if [ "$FRAUD_IP" != "Not available" ]; then
    if curl -f -s http://$FRAUD_IP:8080/health >/dev/null 2>&1; then
        echo "✅ Fraud Detection: OK"
    else
        echo "❌ Fraud Detection: Not responding"
    fi
fi

# Create demo commands file
cat > demo-commands.sh << EOF
#!/bin/bash
# Demo Commands for AI-Enhanced Bank of Anthos

echo "🎬 AI-Enhanced Bank of Anthos Demo Commands"
echo "=========================================="

# Demo credentials
USERNAME="alice"
PASSWORD="password"
FRONTEND_URL="http://$FRONTEND_IP"
ADVISOR_URL="http://$ADVISOR_IP:8080"
FRAUD_URL="http://$FRAUD_IP:8080"

echo ""
echo "1. 🌐 Open Bank of Anthos Frontend:"
echo "   $FRONTEND_URL"
echo "   Login: $USERNAME / $PASSWORD"

echo ""
echo "2. 🤖 Test Financial Advisor AI:"
echo "curl -X POST $ADVISOR_URL/advice \\\\"
echo "  -H 'Content-Type: application/json' \\\\"
echo "  -d '{"
echo "    \"account_id\": \"alice-account\","
echo "    \"query\": \"How can I improve my spending habits?\","
echo "    \"user_token\": \"demo-token\""
echo "  }'"

echo ""
echo "3. 🚨 Test Fraud Detection AI:"
echo "curl -X POST $FRAUD_URL/analyze \\\\"
echo "  -H 'Content-Type: application/json' \\\\"
echo "  -d '{"
echo "    \"account_id\": \"alice-account\","
echo "    \"transaction\": {"
echo "      \"amount\": 500000,"
echo "      \"recipient\": \"unknown-merchant\","
echo "      \"timestamp\": \"2024-01-15T23:30:00Z\""
echo "    }"
echo "  }'"

echo ""
echo "4. 🔍 Check Kubernetes deployment:"
echo "kubectl get pods"
echo "kubectl get services"
echo "kubectl logs -f deployment/financial-advisor-agent"
EOF

chmod +x demo-commands.sh

echo ""
echo "🎉 Demo setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Run: ./demo-commands.sh (shows all demo commands)"
echo "2. Follow the PRACTICAL_DEMO.md guide"
echo "3. Use the service URLs above for your presentation"
echo ""
echo "📖 For detailed demo instructions, see: PRACTICAL_DEMO.md"
