#!/bin/bash

# AI-Enhanced Bank of Anthos Deployment Script
# GKE Turns 10 Hackathon

set -e

# Configuration
PROJECT_ID=${PROJECT_ID:-"your-gcp-project-id"}
REGION=${REGION:-"us-central1"}
CLUSTER_NAME=${CLUSTER_NAME:-"bank-of-anthos"}
IMAGE_TAG=${IMAGE_TAG:-"latest"}

echo "🚀 Deploying AI-Enhanced Bank of Anthos to GKE"
echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo "Cluster: $CLUSTER_NAME"

# Check if gcloud is installed and authenticated
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not found. Please install Google Cloud SDK."
    exit 1
fi

# Set project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "📋 Enabling required Google Cloud APIs..."
gcloud services enable container.googleapis.com
gcloud services enable aiplatform.googleapis.com
gcloud services enable artifactregistry.googleapis.com

# Create GKE cluster if it doesn't exist
echo "🏗️ Creating GKE cluster..."
if ! gcloud container clusters describe $CLUSTER_NAME --region=$REGION &> /dev/null; then
    gcloud container clusters create $CLUSTER_NAME \
        --region=$REGION \
        --num-nodes=3 \
        --machine-type=e2-standard-4 \
        --enable-autoscaling \
        --min-nodes=1 \
        --max-nodes=10 \
        --enable-autorepair \
        --enable-autoupgrade
else
    echo "✅ Cluster $CLUSTER_NAME already exists"
fi

# Get cluster credentials
echo "🔐 Getting cluster credentials..."
gcloud container clusters get-credentials $CLUSTER_NAME --region=$REGION

# Create Artifact Registry repository
echo "📦 Creating Artifact Registry repository..."
if ! gcloud artifacts repositories describe bank-of-anthos-ai --location=$REGION &> /dev/null; then
    gcloud artifacts repositories create bank-of-anthos-ai \
        --repository-format=docker \
        --location=$REGION \
        --description="Bank of Anthos AI Agents"
else
    echo "✅ Artifact Registry repository already exists"
fi

# Configure Docker authentication
gcloud auth configure-docker $REGION-docker.pkg.dev

# Build and push Docker images
echo "🐳 Building and pushing Docker images..."

# MCP Server
echo "Building MCP Server..."
docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/mcp-server:$IMAGE_TAG ./mcp-server/
docker push $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/mcp-server:$IMAGE_TAG

# Financial Advisor Agent
echo "Building Financial Advisor Agent..."
docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/financial-advisor-agent:$IMAGE_TAG ./financial-advisor-agent/
docker push $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/financial-advisor-agent:$IMAGE_TAG

# Fraud Detection Agent
echo "Building Fraud Detection Agent..."
docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/fraud-detection-agent:$IMAGE_TAG ./fraud-detection-agent/
docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/customer-support-agent:$IMAGE_TAG ./customer-support-agent/
docker push $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/fraud-detection-agent:$IMAGE_TAG
docker push $REGION-docker.pkg.dev/$PROJECT_ID/bank-of-anthos-ai/customer-support-agent:$IMAGE_TAG

# Create Google AI API key secret
echo "🔑 Creating Google AI API key secret..."
if ! kubectl get secret google-ai-secret &> /dev/null; then
    echo "Please enter your Google AI API key:"
    read -s GOOGLE_AI_API_KEY
    kubectl create secret generic google-ai-secret \
        --from-literal=api-key="$GOOGLE_AI_API_KEY"
else
    echo "✅ Google AI secret already exists"
fi

# Update deployment files with correct image paths
# echo "📝 Updating deployment files..."
# sed -i "s|PROJECT_ID|$PROJECT_ID|g" k8s-deployments/*.yaml
# sed -i "s|PROJECT_ID|$PROJECT_ID|g" mcp-server/k8s-deployment.yaml

# Deploy Bank of Anthos (original application)
# echo "🏦 Deploying original Bank of Anthos..."
# cd ../bank-of-anthos
# kubectl apply -f ./extras/jwt/jwt-secret.yaml
# kubectl apply -f ./kubernetes-manifests/

# Wait for Bank of Anthos to be ready
# echo "⏳ Waiting for Bank of Anthos to be ready..."
# kubectl wait --for=condition=available --timeout=300s deployment/frontend
# kubectl wait --for=condition=available --timeout=300s deployment/ledgerwriter
# kubectl wait --for=condition=available --timeout=300s deployment/balancereader

# Deploy AI components
echo "🤖 Deploying AI agents..."
cd ../ai-agents

# Deploy MCP Server
kubectl apply -f mcp-server/k8s-deployment.yaml

# Deploy AI Agents
kubectl apply -f k8s-deployments/financial-advisor-deployment.yaml
kubectl apply -f k8s-deployments/fraud-detection-deployment.yaml
kubectl apply -f k8s-deployments/customer-support-deployment.yaml

# Wait for AI components to be ready
echo "⏳ Waiting for AI components to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/mcp-server
kubectl wait --for=condition=available --timeout=300s deployment/financial-advisor-agent
kubectl wait --for=condition=available --timeout=300s deployment/fraud-detection-agent
kubectl wait --for=condition=available --timeout=300s deployment/customer-support-agent

# Get service URLs
echo "🌐 Getting service URLs..."
FRONTEND_IP=$(kubectl get service frontend -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "Bank of Anthos Frontend: http://$FRONTEND_IP"

# Show deployment status
echo "📊 Deployment Status:"
kubectl get pods -l app=frontend
kubectl get pods -l app=mcp-server
kubectl get pods -l app=financial-advisor-agent
kubectl get pods -l app=fraud-detection-agent
kubectl get pods -l app=customer-support-agent

echo "✅ AI-Enhanced Bank of Anthos deployed successfully!"
echo "🎉 Your hackathon submission is ready!"
echo ""
echo "Next steps:"
echo "1. Test the application at http://$FRONTEND_IP"
echo "2. Create demo video showing AI features"
echo "3. Prepare submission materials"
echo "4. Submit to GKE Turns 10 Hackathon!"

