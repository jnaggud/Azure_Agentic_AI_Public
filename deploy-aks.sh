#!/bin/bash
# Deploy Azure Agentic AI to AKS using Helm

set -e

# Configuration
RESOURCE_GROUP="agentic-1"
ACR_NAME="acrai1jd"
AKS_CLUSTER="aks-agentic-ai"
NAMESPACE="agentic-ai"
RELEASE_NAME="staffing-agent"

echo "🚀 Deploying Azure Agentic AI to AKS..."

# Step 1: Build and push to ACR
echo "📦 Building and pushing Docker image to ACR..."
az acr build --registry $ACR_NAME --image staffing-agent:v1 .

# Step 2: Get AKS credentials
echo "🔑 Getting AKS credentials..."
az aks get-credentials --resource-group $RESOURCE_GROUP --name $AKS_CLUSTER

# Step 3: Create namespace
echo "📁 Creating namespace..."
kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

# Step 4: Create secrets (SECURE METHOD)
echo "🔐 Creating secrets..."
read -s -p "Enter your database password: " DB_PASS
echo
read -s -p "Enter your OpenAI API key: " OPENAI_KEY
echo

kubectl create secret generic staffing-agent-secrets \
  --namespace=$NAMESPACE \
  --from-literal=DB_HOST="agentic-2.postgres.database.azure.com" \
  --from-literal=DB_NAME="postgres" \
  --from-literal=DB_USER="jnaggud" \
  --from-literal=DB_PASS="$DB_PASS" \
  --from-literal=DB_PORT="5432" \
  --from-literal=DB_SSLMODE="require" \
  --from-literal=OPENAI_API_KEY="$OPENAI_KEY" \
  --from-literal=REDIS_HOST="$RELEASE_NAME-redis" \
  --from-literal=REDIS_PORT="6379" \
  --dry-run=client -o yaml | kubectl apply -f -

# Step 5: Deploy with Helm
echo "⚡ Deploying with Helm..."
helm upgrade --install $RELEASE_NAME . \
  --namespace $NAMESPACE \
  --set image.repository="$ACR_NAME.azurecr.io/staffing-agent" \
  --set image.tag="v1" \
  --wait

echo "✅ Deployment complete!"
echo "📊 Check status:"
echo "  kubectl get pods -n $NAMESPACE"
echo "  kubectl logs -f deployment/$RELEASE_NAME-staffing-agent -n $NAMESPACE"

# Step 6: Test the deployment
echo "🧪 Testing deployment..."
kubectl run test-pod --image=redis:7-alpine --rm -i --tty --namespace=$NAMESPACE -- redis-cli -h $RELEASE_NAME-redis ping
