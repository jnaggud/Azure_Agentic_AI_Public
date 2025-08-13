# 🤖 Azure Agentic AI Staffing System

**Production-Ready AI Staffing Platform** - A sophisticated cloud-native system that intelligently matches consultants with project requirements using AI agents, deployed on Azure Kubernetes Service (AKS).

## 🎯 **What This System Does**

This is an **event-driven AI staffing platform** that:
- 🔍 **Receives staffing requests** via Redis message streams
- 🧠 **Uses AutoGen AI agents** to intelligently process requests
- 🗄️ **Queries Azure PostgreSQL** database for consultant skills
- 📤 **Returns formatted results** back to Redis for consumption
- 🚀 **Runs on Azure Kubernetes Service** for production scalability

## 🏗️ **Architecture Overview**

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────────┐
│   Client App    │───▶│    Redis     │───▶│   AI Agents     │
│ (Send Request)  │    │  (Message    │    │ (Process &      │
└─────────────────┘    │   Queue)     │    │  Query DB)      │
                       └──────────────┘    └─────────────────┘
                              ▲                      │
                              │                      ▼
                       ┌──────────────┐    ┌─────────────────┐
                       │    Redis     │◀───│  Azure PostgreSQL │
                       │ (Results)    │    │   (Consultants)   │
                       └──────────────┘    └─────────────────┘
```

## ✨ **Key Features**

- **🤖 AI-Powered**: AutoGen agents for intelligent request processing
- **☁️ Cloud-Native**: Deployed on Azure Kubernetes Service (AKS)
- **🔄 Event-Driven**: Redis streams for asynchronous message processing
- **🗄️ Enterprise Database**: Azure Database for PostgreSQL with SSL
- **🐳 Containerized**: Docker + Helm for easy deployment and scaling
- **🔒 Production-Ready**: Security best practices, health checks, monitoring
- **📊 Scalable**: Kubernetes horizontal pod autoscaling support framework.

## 🏗️ **Technology Stack**

- **☁️ Cloud Platform**: Azure Kubernetes Service (AKS)
- **🗄️ Database**: Azure Database for PostgreSQL (consultant profiles and skills)
- **📨 Message Queue**: Redis Streams (request/response handling)
- **🤖 AI Framework**: AutoGen with OpenAI GPT models
- **🐳 Containerization**: Docker + Helm Charts
- **🔐 Security**: Kubernetes Secrets, SSL/TLS, non-root containers
- **📊 Monitoring**: Kubernetes health probes and logging

## 🚀 **Deployment Options**

### **Option 1: Production AKS Deployment (Recommended)**

**Automated one-command deployment:**
```bash
./deploy-aks.sh
```

**Manual step-by-step deployment:**
```bash
# Build and push to Azure Container Registry
az acr build --registry acrai1jd --image staffing-agent:v1 .

# Get AKS credentials
az aks get-credentials --resource-group agentic-1 --name aks-agentic-ai

# Create namespace
kubectl create namespace agentic-ai

# Create secrets (replace with your credentials)
kubectl create secret generic staffing-agent-secrets \
  --namespace=agentic-ai \
  --from-literal=DB_HOST="your-server.postgres.database.azure.com" \
  --from-literal=DB_PASS="your-password" \
  --from-literal=OPENAI_API_KEY="your-api-key" \
  # ... other secrets

# Deploy with Helm
helm install staffing-agent . --namespace agentic-ai \
  --set image.repository=acrai1jd.azurecr.io/staffing-agent \
  --set image.tag=v1
```

### **Option 2: Local Development with Docker**

```bash
# Start the system
docker-compose up --build

# Test the system
python send_test_request.py
```

## 🧪 **Testing the System**

### **AKS Deployment Testing**

1. **Port forward Redis (for external testing):**
   ```bash
   kubectl port-forward service/staffing-agent-redis 6379:6379 -n agentic-ai
   ```

2. **Send test requests:**
   ```bash
   python send_test_request.py
   ```

3. **Monitor pods:**
   ```bash
   kubectl get pods -n agentic-ai
   kubectl logs -f deployment/staffing-agent-staffing-agent -n agentic-ai
   ```

### **Local Development Testing**

1. **Initialize database (one-time setup):**
   ```bash
   python Generate_Data.py
   ```

2. **Start with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

3. **Test the system:**
   ```bash
   python send_test_request.py
   python check_redis_results.py
   ```

### **Available Test Commands**

```bash
# Test specific skills
python send_test_request.py Python
python send_test_request.py "Machine Learning"
python send_test_request.py Docker

# Check results
python check_redis_results.py
```

## 📦 Available Skills in Database

- **Python** (Alice, Bob, Eve)
- **JavaScript** (Alice)
- **Machine Learning** (Bob)
- **Docker, Kubernetes, AWS** (Carol)
- **Swift, Kotlin, React Native** (David)
- **TensorFlow, PyTorch** (Eve)

## 📊 **Monitoring & Operations**

### **AKS Monitoring**

```bash
# Check pod status
kubectl get pods -n agentic-ai

# View application logs
kubectl logs -f deployment/staffing-agent-staffing-agent -n agentic-ai

# View Redis logs
kubectl logs -f deployment/staffing-agent-redis -n agentic-ai

# Check services
kubectl get services -n agentic-ai

# Describe pod for troubleshooting
kubectl describe pod <pod-name> -n agentic-ai
```

### **Scaling Operations**

```bash
# Scale the application
kubectl scale deployment staffing-agent-staffing-agent --replicas=3 -n agentic-ai

# Update image version
helm upgrade staffing-agent . --namespace agentic-ai \
  --set image.tag=v2

# Rollback deployment
helm rollback staffing-agent 1 --namespace agentic-ai
```

### **Local Development**

```bash
# Quick local development setup
conda activate azure_agentic_ai
docker run -d -p 6379:6379 redis:7-alpine
python main.py
```

## 🔒 **Security Features**

- **🔐 Kubernetes Secrets**: Database credentials and API keys
- **🔒 SSL/TLS**: Encrypted database connections
- **🚫 Non-root containers**: Security best practices
- **🌐 Network policies**: Isolated pod communication
- **📊 Health probes**: Automated health monitoring

## 📚 **Documentation**

- **`DIRECTIONS.md`**: Complete setup guide for new developers
- **`helm-reference/`**: Helm template examples
- **`Chart.yaml`**: Helm chart metadata
- **`values.yaml`**: Deployment configuration

## 🎆 **What's Next?**

- **Horizontal Pod Autoscaling**: Automatic scaling based on CPU/memory
- **Ingress Controller**: External access with load balancing
- **Monitoring Stack**: Prometheus + Grafana integration
- **CI/CD Pipeline**: Automated deployments with GitHub Actions
- **Multi-environment**: Dev/Staging/Production namespaces

## 🛠️ Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Verify Azure PostgreSQL credentials in `.env`
   - Check firewall rules allow Docker container IP
   - Ensure SSL mode is set to `require`

2. **OpenAI API Errors**
   - Verify API key is valid and has credits
   - Check rate limits

3. **Redis Connection Issues**
   - Ensure Redis container is running: `docker-compose ps`
   - Check port 6379 is not in use by another service

### Logs

```bash
# Application logs
docker-compose logs -f agentic-ai

# Redis logs
docker-compose logs -f redis

# All logs
docker-compose logs -f
```

## 🔒 Security Notes

- Environment variables are loaded from `.env` file
- Database connections use SSL (`require` mode)
- Application runs as non-root user in container
- Sensitive data should not be committed to version control

## 📈 Production Considerations

- Use Docker secrets for sensitive environment variables
- Implement proper logging instead of print statements
- Add monitoring and alerting
- Consider Redis persistence configuration
- Scale with multiple container instances
- Use a reverse proxy (nginx) for web interfaces

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with Docker Compose
5. Submit a pull request

## 💰 **Azure Cost Management**

### **💸 Current Monthly Costs**

| Service | Configuration | Estimated Cost |
|---------|---------------|----------------|
| **AKS Cluster** | 2x Standard_B2s nodes | $85-150/month |
| **PostgreSQL** | GP_Gen5_2 with storage | $110-170/month |
| **Container Registry** | Basic tier | $5-10/month |
| **Load Balancer** | Standard | $20/month |
| **Total** | | **$220-350/month** |

### **🛑 Cost Optimization Commands**

#### **Stop AKS Cluster (Save ~$105-170/month)**
```bash
# Stop cluster when not developing
az aks stop --resource-group agentic-1 --name aks-agentic-ai

# Start cluster when needed
az aks start --resource-group agentic-1 --name aks-agentic-ai

# Check cluster status
az aks show --resource-group agentic-1 --name aks-agentic-ai --query "powerState"
```

#### **Scale Down PostgreSQL (Save ~$50-100/month)**
```bash
# Scale down to Basic tier for development
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name B_Gen5_1

# Scale back up for production
az postgres server update \
  --resource-group agentic-1 \
  --name agentic-2 \
  --sku-name GP_Gen5_2
```

#### **Complete Cleanup (Delete Everything)**
```bash
# ⚠️ WARNING: This deletes ALL resources!
az group delete --name agentic-1 --yes --no-wait
```

### **💡 Development Cost Strategy**

**For Active Development (This Week):**
- ✅ **Keep AKS running** for testing and development
- ✅ **Keep PostgreSQL running** (data persistence)
- ✅ **Monitor costs** daily in Azure portal

**For Inactive Periods:**
- 🛑 **Stop AKS cluster** (saves $3-5/day)
- 🔄 **Scale down PostgreSQL** to Basic tier
- 📊 **Set up cost alerts** at $50, $100, $200

**For Long-term Storage:**
- 💾 **Export database** to local backup
- 🗂️ **Keep container images** in ACR (cheap)
- 📋 **Delete resource group** entirely
- 🔄 **Recreate from documentation** when needed

### **📊 Cost Monitoring**

```bash
# Check current costs
az consumption usage list --output table

# Set up cost alerts
az monitor action-group create \
  --resource-group agentic-1 \
  --name cost-alerts \
  --short-name costs
```

---

**Status**: ✅ Production Ready - Successfully processing staffing requests end-to-end!
