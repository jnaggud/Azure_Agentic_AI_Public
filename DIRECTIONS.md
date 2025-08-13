# 🚀 Complete Setup Guide: Azure Agentic AI Staffing System

**For Junior Developers** - This guide will walk you through recreating the entire Azure Agentic AI staffing system from scratch, including Azure setup, containerization, and Kubernetes deployment.

---

## 📋 **Table of Contents**

1. [System Overview](#-system-overview)
2. [Prerequisites](#-prerequisites)
3. [Azure Infrastructure Setup](#-azure-infrastructure-setup)
4. [Local Development Setup](#-local-development-setup)
5. [Database Setup](#-database-setup)
6. [Containerization](#-containerization)
7. [Kubernetes Deployment](#-kubernetes-deployment)
8. [Testing & Validation](#-testing--validation)
9. [Monitoring & Operations](#-monitoring--operations)
10. [Troubleshooting](#-troubleshooting)

---

## 🎯 **System Overview**

### **What This System Does**

The Azure Agentic AI Staffing System is an **event-driven AI platform** that:

1. **Receives staffing requests** via Redis message streams
2. **Uses AutoGen AI agents** to intelligently process requests
3. **Queries Azure PostgreSQL** database for consultant skills
4. **Returns formatted results** back to Redis for consumption
5. **Runs on Azure Kubernetes Service** for production scalability

### **Architecture Flow**

```
Client Request → Redis Queue → AI Agent → PostgreSQL → Formatted Response → Redis Results
```

### **Key Components**

- **🤖 AI Agents**: AutoGen framework with OpenAI GPT models
- **🗄️ Database**: Azure Database for PostgreSQL (consultant profiles)
- **📨 Message Queue**: Redis Streams (asynchronous processing)
- **☁️ Cloud Platform**: Azure Kubernetes Service (AKS)
- **🐳 Containerization**: Docker + Helm Charts

---

## 🔧 **Prerequisites**

### **Required Software**

Install these tools before starting:

```bash
# 1. Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# 2. Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# 3. Kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/darwin/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/

# 4. Helm
curl https://baltocdn.com/helm/signing.asc | gpg --dearmor | sudo tee /usr/share/keyrings/helm.gpg > /dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/helm.gpg] https://baltocdn.com/helm/stable/debian/ all main" | sudo tee /etc/apt/sources.list.d/helm-stable-debian.list
sudo apt-get update
sudo apt-get install helm

# 5. Python Environment
conda create -n azure_agentic_ai python=3.11
conda activate azure_agentic_ai
```

### **Required Accounts & Keys**

- **Azure Account** with active subscription
- **OpenAI API Key** (from https://platform.openai.com/)
- **GitHub Account** (for version control)

---

## ☁️ **Azure Infrastructure Setup**

### **Step 1: Login to Azure**

```bash
# Login to Azure
az login

# Set your subscription (replace with your subscription ID)
az account set --subscription "your-subscription-id"

# Verify login
az account show
```

### **Step 2: Create Resource Group**

```bash
# Create resource group
az group create --name agentic-1 --location eastus

# Verify creation
az group show --name agentic-1
```

**What this does**: Creates a logical container for all your Azure resources.

### **Step 3: Create Azure Database for PostgreSQL**

```bash
# Create PostgreSQL server
az postgres server create \
  --resource-group agentic-1 \
  --name agentic-2 \
  --location eastus \
  --admin-user jnaggud \
  --admin-password "YourSecurePassword123!" \
  --sku-name GP_Gen5_2 \
  --version 11

# Configure firewall (allow Azure services)
az postgres server firewall-rule create \
  --resource-group agentic-1 \
  --server agentic-2 \
  --name AllowAzureServices \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 0.0.0.0

# Allow your local IP (replace with your IP)
az postgres server firewall-rule create \
  --resource-group agentic-1 \
  --server agentic-2 \
  --name AllowLocalIP \
  --start-ip-address YOUR_LOCAL_IP \
  --end-ip-address YOUR_LOCAL_IP
```

**What this does**: Creates a managed PostgreSQL database server with SSL encryption and firewall rules.

### **Step 4: Create Azure Container Registry (ACR)**

```bash
# Create ACR (name must be globally unique)
az acr create \
  --resource-group agentic-1 \
  --name acrai1jd \
  --sku Basic \
  --admin-enabled true

# Login to ACR
az acr login --name acrai1jd
```

**What this does**: Creates a private Docker registry for storing your container images securely.

### **Step 5: Create Azure Kubernetes Service (AKS)**

```bash
# Create AKS cluster
az aks create \
  --resource-group agentic-1 \
  --name aks-agentic-ai \
  --node-count 2 \
  --node-vm-size Standard_B2s \
  --enable-managed-identity \
  --attach-acr acrai1jd \
  --generate-ssh-keys

# Get AKS credentials
az aks get-credentials --resource-group agentic-1 --name aks-agentic-ai

# Verify cluster access
kubectl get nodes
```

**What this does**: Creates a managed Kubernetes cluster with 2 nodes and connects it to your container registry.

---

## 💻 **Local Development Setup**

### **Step 1: Clone the Repository**

```bash
# Clone the project
git clone <your-repo-url>
cd Azure_Agentic_AI

# Create Python environment
conda create -n azure_agentic_ai python=3.11
conda activate azure_agentic_ai
```

### **Step 2: Install Dependencies**

```bash
# Install Python packages
pip install -r requirements.txt
```

### **Step 3: Configure Environment Variables**

Create a `.env` file with your credentials:

```bash
# Create .env file
cat > .env << EOF
# Database Configuration
DB_HOST=agentic-2.postgres.database.azure.com
DB_NAME=postgres
DB_USER=jnaggud
DB_PASS=YourSecurePassword123!
DB_PORT=5432
DB_SSLMODE=require

# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Redis Configuration (for local development)
REDIS_HOST=localhost
REDIS_PORT=6379
EOF
```

**What this does**: Configures connection strings and API keys for all services.

---

## 🗄️ **Database Setup**

### **Step 1: Test Database Connection**

```bash
# Test connection
python -c "
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(
    host=os.getenv('DB_HOST'),
    database=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    port=os.getenv('DB_PORT'),
    sslmode=os.getenv('DB_SSLMODE')
)
print('✅ Database connection successful!')
conn.close()
"
```

### **Step 2: Initialize Database Schema**

```bash
# Create tables and sample data
python Generate_Data.py
```

**What this does**: Creates the `consultants` and `consultant_skills` tables and populates them with sample data.

### **Step 3: Verify Data**

```bash
# Check data was created
python -c "
from database_tools import find_consultants_by_skill
print(find_consultants_by_skill('Python'))
"
```

---

## 🐳 **Containerization**

### **Step 1: Understand the Dockerfile**

The `Dockerfile` creates a secure, production-ready container:

```dockerfile
# Multi-stage build for security
FROM python:3.11-slim

# Install system dependencies for PostgreSQL
RUN apt-get update && apt-get install -y \
    gcc g++ libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app

# Set working directory
WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Switch to non-root user
USER app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import redis; r=redis.Redis(host='redis'); r.ping()" || exit 1

# Run the application
CMD ["python", "main.py"]
```

**What this does**: Creates a secure container with PostgreSQL drivers, health checks, and non-root user.

### **Step 2: Test Local Container Build**

```bash
# Build the Docker image
docker build -t staffing-agent:local .

# Test with local Redis
docker run -d --name redis-test -p 6379:6379 redis:7-alpine
docker run --network host --env-file .env staffing-agent:local
```

### **Step 3: Test with Docker Compose**

```bash
# Start the full system
docker-compose up --build

# Test the system
python send_test_request.py
```

**What this does**: Runs the complete system locally with Redis and your application.

---

## ☸️ **Kubernetes Deployment**

### **Step 1: Understand Helm Charts**

The project uses Helm for Kubernetes deployment:

- **`Chart.yaml`**: Chart metadata and version
- **`values.yaml`**: Configuration values (image, replicas, resources)
- **`templates/Deployment.yaml`**: Kubernetes deployment with health checks
- **`templates/redis-deployment.yaml`**: Redis service deployment

### **Step 2: Build and Push to ACR**

```bash
# Build and push image to Azure Container Registry
az acr build --registry acrai1jd --image staffing-agent:v1 .
```

**What this does**: Builds your Docker image in Azure and stores it in your private registry.

### **Step 3: Create Kubernetes Namespace**

```bash
# Create namespace for the application
kubectl create namespace agentic-ai
```

**What this does**: Creates an isolated environment for your application in Kubernetes.

### **Step 4: Create Kubernetes Secrets**

```bash
# Create secrets with your credentials
kubectl create secret generic staffing-agent-secrets \
  --namespace=agentic-ai \
  --from-literal=DB_HOST="agentic-2.postgres.database.azure.com" \
  --from-literal=DB_NAME="postgres" \
  --from-literal=DB_USER="jnaggud" \
  --from-literal=DB_PASS="YourSecurePassword123!" \
  --from-literal=DB_PORT="5432" \
  --from-literal=DB_SSLMODE="require" \
  --from-literal=OPENAI_API_KEY="sk-your-openai-api-key-here" \
  --from-literal=REDIS_HOST="staffing-agent-redis" \
  --from-literal=REDIS_PORT="6379"
```

**What this does**: Securely stores sensitive configuration data in Kubernetes.

### **Step 5: Deploy with Helm**

```bash
# Deploy the application
helm install staffing-agent . --namespace agentic-ai \
  --set image.repository=acrai1jd.azurecr.io/staffing-agent \
  --set image.tag=v1

# Check deployment status
kubectl get pods -n agentic-ai
```

**What this does**: Deploys your application and Redis to Kubernetes using Helm charts.

### **Step 6: Automated Deployment (Optional)**

For future deployments, use the automated script:

```bash
# Make script executable
chmod +x deploy-aks.sh

# Run automated deployment
./deploy-aks.sh
```

**What this does**: Automates the entire build, push, and deploy process.

---

## 🧪 **Testing & Validation**

### **Step 1: Check Pod Status**

```bash
# Verify pods are running
kubectl get pods -n agentic-ai

# Expected output:
# NAME                                             READY   STATUS    RESTARTS   AGE
# staffing-agent-redis-xxx                         1/1     Running   0          2m
# staffing-agent-staffing-agent-xxx                1/1     Running   0          2m
```

### **Step 2: Check Application Logs**

```bash
# View application logs
kubectl logs -f deployment/staffing-agent-staffing-agent -n agentic-ai

# Expected output:
# Connected to Redis at staffing-agent-redis:6379
# Listening for requests on Redis stream 'staffing_requests'...
```

### **Step 3: Test End-to-End Functionality**

```bash
# Port forward Redis for testing
kubectl port-forward service/staffing-agent-redis 6379:6379 -n agentic-ai &

# Send test request
python send_test_request.py

# Expected output:
# ✅ Connected to Redis at localhost:6379
# ✅ Sent request for 'Python' skill
# ✅ Found 1 recent results:
#    Found 3 consultants with 'Python' skill: Alice Johnson, Bob Smith, Eve Brown
```

**What this does**: Validates that the entire system works end-to-end.

---

## 📊 **Monitoring & Operations**

### **Daily Operations**

```bash
# Check system health
kubectl get pods -n agentic-ai
kubectl get services -n agentic-ai

# View recent logs
kubectl logs --tail=50 deployment/staffing-agent-staffing-agent -n agentic-ai

# Monitor resource usage
kubectl top pods -n agentic-ai
```

### **Scaling Operations**

```bash
# Scale application horizontally
kubectl scale deployment staffing-agent-staffing-agent --replicas=3 -n agentic-ai

# Update to new version
helm upgrade staffing-agent . --namespace agentic-ai --set image.tag=v2

# Rollback if needed
helm rollback staffing-agent 1 --namespace agentic-ai
```

### **Backup Operations**

```bash
# Backup Helm values
helm get values staffing-agent -n agentic-ai > backup-values.yaml

# Export secrets (for disaster recovery)
kubectl get secret staffing-agent-secrets -n agentic-ai -o yaml > backup-secrets.yaml
```

---

## 🔧 **Troubleshooting**

### **Common Issues & Solutions**

#### **1. Pod Not Starting**

```bash
# Check pod events
kubectl describe pod <pod-name> -n agentic-ai

# Common causes:
# - Image pull errors (check ACR credentials)
# - Secret not found (verify secret creation)
# - Resource limits (check node capacity)
```

#### **2. Database Connection Issues**

```bash
# Test database connectivity from pod
kubectl exec -it <pod-name> -n agentic-ai -- python -c "
import psycopg2
import os
conn = psycopg2.connect(
    host=os.environ['DB_HOST'],
    database=os.environ['DB_NAME'],
    user=os.environ['DB_USER'],
    password=os.environ['DB_PASS'],
    sslmode=os.environ['DB_SSLMODE']
)
print('Database connection successful!')
"

# Common causes:
# - Firewall rules (check Azure PostgreSQL firewall)
# - Wrong credentials (verify secrets)
# - SSL issues (ensure sslmode=require)
```

#### **3. Redis Connection Issues**

```bash
# Test Redis connectivity
kubectl exec -it <redis-pod-name> -n agentic-ai -- redis-cli ping

# Check service DNS resolution
kubectl exec -it <app-pod-name> -n agentic-ai -- nslookup staffing-agent-redis
```

#### **4. OpenAI API Issues**

```bash
# Check API key format
kubectl exec -it <pod-name> -n agentic-ai -- python -c "
import os
key = os.environ['OPENAI_API_KEY']
print(f'Key starts with: {key[:10]}...')
print(f'Key length: {len(key)}')
"

# Valid OpenAI keys start with 'sk-' and are ~51 characters
```

### **Emergency Procedures**

#### **Complete System Reset**

```bash
# Delete everything and start fresh
helm uninstall staffing-agent -n agentic-ai
kubectl delete namespace agentic-ai
kubectl create namespace agentic-ai

# Recreate secrets and redeploy
# (follow deployment steps again)
```

#### **Database Recovery**

```bash
# Reinitialize database if corrupted
python Generate_Data.py

# Verify data integrity
python -c "from database_tools import find_consultants_by_skill; print(find_consultants_by_skill('Python'))"
```

---

## 🎯 **Success Criteria**

You've successfully deployed the system when:

✅ **Azure Infrastructure**: Resource group, PostgreSQL, ACR, and AKS are created  
✅ **Database**: Tables created with sample consultant data  
✅ **Container Registry**: Docker image built and pushed to ACR  
✅ **Kubernetes**: Pods running with 1/1 Ready status  
✅ **Networking**: Redis service accessible within cluster  
✅ **End-to-End**: Test request returns consultant results  
✅ **Monitoring**: Logs show successful Redis connection and request processing  

---

## 🚀 **Next Steps**

After successful deployment, consider:

1. **Set up CI/CD pipeline** with GitHub Actions
2. **Add monitoring** with Prometheus and Grafana
3. **Configure ingress** for external access
4. **Implement autoscaling** based on CPU/memory
5. **Add multiple environments** (dev/staging/prod)
6. **Set up backup strategies** for data persistence

---

## 📞 **Support**

If you encounter issues:

1. **Check the logs** first: `kubectl logs -f deployment/staffing-agent-staffing-agent -n agentic-ai`
2. **Verify prerequisites** are installed correctly
3. **Double-check credentials** in secrets
4. **Review Azure firewall rules** for database access
5. **Consult the troubleshooting section** above

**Remember**: This is a production-ready system. Take time to understand each component before making changes!

---

## 💰 **Azure Cost Management & Optimization**

### **💸 Understanding Your Azure Costs**

After following this guide, you'll have created these billable resources:

| **Service** | **Configuration** | **Monthly Cost** | **Daily Cost** |
|-------------|-------------------|------------------|----------------|
| **AKS Cluster** | 2x Standard_B2s nodes | $85-150 | $3-5 |
| **PostgreSQL** | GP_Gen5_2 + storage | $110-170 | $4-6 |
| **Container Registry** | Basic tier | $5-10 | $0.15-0.30 |
| **Load Balancer** | Standard LB | $20 | $0.65 |
| **Storage** | Disks + backups | $10-20 | $0.30-0.65 |
| **💵 TOTAL** | | **$230-370/month** | **$8-12/day** |

### **🛑 Cost Optimization Strategies**

#### **🏃 For Active Development (This Week)**

**Keep everything running** for seamless development:

```bash
# Monitor your daily costs
az consumption usage list --output table

# Set up cost alerts (recommended)
az monitor action-group create \
  --resource-group agentic-1 \
  --name cost-alerts \
  --short-name costs
```

**Expected cost: $8-12/day** ✅

#### **🚫 For Inactive Development (Weekends/Breaks)**

**Stop AKS cluster** to save ~70% of costs:

```bash
# Stop AKS cluster (saves $3-5/day)
az aks stop --resource-group agentic-1 --name aks-agentic-ai

# Verify it's stopped
az aks show --resource-group agentic-1 --name aks-agentic-ai --query "powerState"

# Start when you resume development
az aks start --resource-group agentic-1 --name aks-agentic-ai
```

**Expected cost: $4-7/day** ✅

#### **💾 For Long-term Storage (Months)**

**Scale down PostgreSQL** for minimal costs:

```bash
# Scale down to Basic tier (saves ~$50-100/month)
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name B_Gen5_1

# Export your data first (backup)
pg_dump -h agentic-2.postgres.database.azure.com \
  -U jnaggud -d postgres > backup.sql

# Scale back up when needed
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name GP_Gen5_2
```

**Expected cost: $1-3/day** ✅

#### **🗂️ Complete Cleanup (Delete Everything)**

**For extended breaks** (you can recreate everything from this guide):

```bash
# Export database backup first
pg_dump -h agentic-2.postgres.database.azure.com \
  -U jnaggud -d postgres > backup-$(date +%Y%m%d).sql

# Delete entire resource group
# ⚠️ WARNING: This deletes EVERYTHING!
az group delete --name agentic-1 --yes --no-wait

# Verify deletion
az group exists --name agentic-1
```

**Expected cost: $0/day** ✅

### **📊 Cost Monitoring Commands**

#### **Daily Cost Checks**

```bash
# Check current month's costs
az consumption usage list \
  --start-date $(date -d "$(date +%Y-%m-01)" +%Y-%m-%d) \
  --end-date $(date +%Y-%m-%d) \
  --output table

# Check resource group costs
az consumption usage list \
  --resource-group agentic-1 \
  --output table

# Get cost breakdown by service
az consumption usage list \
  --resource-group agentic-1 \
  --query "[].{Service:meterName,Cost:pretaxCost,Currency:currency}" \
  --output table
```

#### **Set Up Cost Alerts**

```bash
# Create action group for notifications
az monitor action-group create \
  --resource-group agentic-1 \
  --name cost-alerts \
  --short-name costs \
  --action email your-email@example.com your-name

# Create budget alert at $100
az consumption budget create \
  --resource-group agentic-1 \
  --budget-name monthly-budget \
  --amount 100 \
  --time-grain Monthly \
  --start-date $(date +%Y-%m-01) \
  --end-date $(date -d "+1 year" +%Y-%m-%d)
```

### **💡 Smart Development Workflow**

#### **Daily Development Routine**

```bash
# Morning: Start your environment
az aks start --resource-group agentic-1 --name aks-agentic-ai
kubectl get pods -n agentic-ai  # Verify pods are running

# Development work...
# Test, deploy, iterate

# Evening: Stop to save costs
az aks stop --resource-group agentic-1 --name aks-agentic-ai
```

#### **Weekend/Break Routine**

```bash
# Before break: Stop everything
az aks stop --resource-group agentic-1 --name aks-agentic-ai

# Optional: Scale down database
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name B_Gen5_1

# After break: Resume development
az aks start --resource-group agentic-1 --name aks-agentic-ai
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name GP_Gen5_2
```

### **🔄 Recreation from Backup**

If you deleted everything and want to recreate:

```bash
# 1. Follow the Azure Infrastructure Setup section again
# 2. Restore database from backup
psql -h agentic-2.postgres.database.azure.com \
  -U jnaggud -d postgres < backup-20250812.sql

# 3. Redeploy application
./deploy-aks.sh
```

### **🎯 Cost Optimization Summary**

| **Scenario** | **Actions** | **Daily Cost** | **Monthly Cost** |
|--------------|-------------|----------------|------------------|
| **Active Development** | Keep everything running | $8-12 | $240-360 |
| **Inactive (AKS stopped)** | Stop AKS cluster | $4-7 | $120-210 |
| **Long-term (scaled down)** | Stop AKS + scale DB | $1-3 | $30-90 |
| **Complete cleanup** | Delete resource group | $0 | $0 |

**💡 Recommendation for this week**: Keep everything running for smooth development, then stop AKS cluster during nights/weekends.

---

*This guide was created to enable any junior developer to recreate the entire Azure Agentic AI Staffing System from scratch. Follow each step carefully and you'll have a working, scalable AI system running on Azure Kubernetes Service!* 🎉
