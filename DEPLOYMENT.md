# 🚀 Deployment Guide - Azure Agentic AI

## Quick Start Deployment Options

### 1. 🏠 **Local Development**
```bash
docker-compose up --build
```

### 2. 🌐 **VPS/Server Deployment**
```bash
# Copy files to server
scp -r . user@your-server:/opt/agentic-ai/

# SSH to server and run
ssh user@your-server
cd /opt/agentic-ai
chmod +x deploy-vps.sh
./deploy-vps.sh
```

### 3. ☁️ **Cloud Deployment**

#### **Azure Container Instances**
```bash
# 1. Push to Azure Container Registry
az acr build --registry myregistry --image staffing-agent:v1 .

# 2. Deploy to ACI
az container create \
  --resource-group myResourceGroup \
  --name staffing-agent \
  --image myregistry.azurecr.io/staffing-agent:v1 \
  --secure-environment-variables \
    DB_HOST=agentic-2.postgres.database.azure.com \
    DB_USER=jnaggud \
    DB_PASS=your-password \
    OPENAI_API_KEY=your-key \
  --ports 6379
```

#### **AWS ECS Fargate**
```bash
# 1. Create task definition
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json

# 2. Create service
aws ecs create-service \
  --cluster my-cluster \
  --service-name staffing-agent \
  --task-definition staffing-agent:1 \
  --desired-count 1 \
  --launch-type FARGATE
```

#### **Google Cloud Run**
```bash
# 1. Build and deploy
gcloud run deploy staffing-agent \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars DB_HOST=your-db,OPENAI_API_KEY=your-key
```

### 4. 🎯 **Kubernetes Deployment**
```bash
# 1. Update image in k8s-deployment.yaml
# 2. Apply manifests
kubectl apply -f k8s-deployment.yaml

# 3. Check status
kubectl get pods -n agentic-ai
kubectl logs -f deployment/staffing-agent -n agentic-ai
```

### 5. 🐳 **Docker Hub Deployment**
```bash
# 1. Push to Docker Hub
chmod +x push-to-registry.sh
./push-to-registry.sh

# 2. Deploy anywhere
docker run -d \
  --name staffing-agent \
  -e DB_HOST=your-db \
  -e OPENAI_API_KEY=your-key \
  your-username/staffing-agent:v1
```

## 🔧 **Environment Configuration**

### Required Environment Variables
```env
# Database
DB_HOST=agentic-2.postgres.database.azure.com
DB_NAME=postgres
DB_USER=jnaggud
DB_PASS=your-password
DB_PORT=5432
DB_SSLMODE=require

# OpenAI
OPENAI_API_KEY=your-openai-api-key

# Redis (if external)
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Cloud-Specific Considerations

#### **Azure**
- Use Azure Container Registry (ACR)
- Azure Database for PostgreSQL (already configured)
- Azure Redis Cache (optional)
- Azure Container Instances or AKS

#### **AWS**
- Use Amazon ECR for images
- Amazon RDS for PostgreSQL
- Amazon ElastiCache for Redis
- ECS Fargate or EKS

#### **Google Cloud**
- Use Container Registry or Artifact Registry
- Cloud SQL for PostgreSQL
- Memorystore for Redis
- Cloud Run or GKE

## 🔒 **Security Best Practices**

1. **Never commit secrets** - Use cloud secret managers
2. **Use HTTPS** for all external communications
3. **Network isolation** - Deploy in private subnets
4. **Resource limits** - Set CPU/memory limits
5. **Health checks** - Configure liveness/readiness probes

## 📊 **Monitoring & Logging**

```bash
# Docker Compose logs
docker-compose logs -f

# Kubernetes logs
kubectl logs -f deployment/staffing-agent -n agentic-ai

# Cloud provider logs
# Azure: Azure Monitor
# AWS: CloudWatch
# GCP: Cloud Logging
```

## 🚀 **Scaling**

### Horizontal Scaling
```yaml
# Kubernetes
replicas: 5

# Docker Compose
deploy:
  replicas: 3
```

### Load Balancing
- Use cloud load balancers
- Configure health checks
- Set up auto-scaling policies

---

**Your Azure Agentic AI system is now ready for production deployment anywhere Docker runs!** 🎯
