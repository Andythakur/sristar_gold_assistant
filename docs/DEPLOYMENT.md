# SriStar Gold Assistant - Deployment Guide

This guide covers deployment to Microsoft Azure for production use.

---

## Prerequisites

1. **Azure Account** - Sign up at azure.com
2. **Azure CLI** - Install from https://docs.microsoft.com/en-us/cli/azure/install-azure-cli
3. **GitHub/Git** - For CI/CD deployment
4. **OpenAI API Key** - Get from openai.com

---

## Step 1: Azure Resource Setup

### Create Resource Group
```bash
az group create --name sristar-rg --location centralindia
```

### Create Azure SQL Database
```bash
az sql server create \
  --name sristar-sql \
  --resource-group sristar-rg \
  --location centralindia \
  --admin-admin sristar_admin \
  --admin-password YourSecurePassword123!

az sql db create \
  --name sristar-db \
  --server sristar-sql \
  --resource-group sristar-rg \
  --service-tier Basic \
  --capacity 5
```

### Create App Service Plan
```bash
az appservice plan create \
  --name sristar-plan \
  --resource-group sristar-rg \
  --location centralindia \
  --sku B1
```

### Create Web App
```bash
az webapp create \
  --name sristar-gold-assistant \
  --resource-group sristar-rg \
  --plan sristar-plan \
  --runtime "PYTHON:3.11"
```

---

## Step 2: Environment Configuration

Create `.env` file:
```env
# App Configuration
APP_NAME="SriStar Gold Assistant"
APP_VERSION="1.0.0"
ENVIRONMENT="production"
DEBUG=false

# Database
DATABASE_URL="postgresql+asyncpg://username:password@sristar-sql.database.azure.com:5432/sristar_db"

# Redis
REDIS_URL="redis://redis.cache.windows.net:6380"

# OpenAI
OPENAI_API_KEY="sk-your-key-here"

# Security
SECRET_KEY="your-32-character-secret-key-here"
JWT_ALGORITHM="HS256"
JWT_EXPIRATION_MINUTES=60
OTP_SECRET_KEY="your-otp-secret-key"
ENCRYPTION_KEY="your-32-byte-encryption-key-here"

# Logging
LOG_LEVEL="WARNING"
```

---

## Step 3: Deploy Code

### Option A: GitHub Deployment
1. Push code to GitHub
2. Connect GitHub in Azure Portal
3. Enable continuous deployment

### Option B: Azure CLI Deploy
```bash
az webapp deployment source config-local-git \
  --name sristar-gold-assistant \
  --resource-group sristar-rg

git remote add azure <deployment-url>

git push azure main
```

### Option C: ZIP Deploy
```bash
zip -r deployment.zip backend frontend data
az webapp deployment source --name sristar-gold-assistant --resource-group sristar-rg --type zip
az webapp deployment source --operation start --name sristar-gold-assistant --resource-group sristar-rg
```

---

## Step 4: Configure Application Settings

In Azure Portal:
1. Go to Configuration
2. Add these App Settings:
   - `WEBSITE_ENABLE_DYNAMIC_SOCKET` = true
   - `PYTHON_VERSION` = 3.11
   - `SCM_DO_BUILD_DURING_DEPLOYMENT` = true

---

## Step 5: Custom Domain (Optional)

```bash
az webapp config hostname add \
  --hostname www.sristargold.com \
  --resource-group sristar-rg \
  --name sristar-gold-assistant

# Add SSL binding
az webapp up hostname bind \
  --hostname www.sristargold.com \
  --resource-group sristar-rg \
  --name sristar-gold-assistant \
  --ssl-thumbprint <thumbprint>
```

---

## Step 6: Verify Deployment

1. Check application logs:
```bash
az webapp log tail \
  --name sristar-gold-assistant \
  --resource-group sristar-rg
```

2. Test endpoints:
```bash
curl https://sristar-gold-assistant.azurewebsites.net/health
```

---

## Local Development

### Setup
```bash
# Clone repository
git clone https://github.com/yourorg/sristar-gold-assistant.git
cd sristar-gold-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your keys

# Run database migrations
python -c "import database; import asyncio; asyncio.run(database.init_db())"

# Start the server
uvicorn main:app --reload
```

### Run Frontend
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

---

## Docker Deployment (Optional)

### Build Image
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .
COPY data/ ./data/

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Deploy
```bash
docker build -t sristar-gold-assistant .
docker run -p 8000:8000 --env-file .env sristar-gold-assistant
```

---

## Monitoring & Alerts

### Application Insights
```bash
az monitor app-insights component create \
  --app sristar-insights \
  --location centralindia \
  --resource-group sristar-rg
```

### Set up Alerts
In Azure Portal → Monitor → Alerts:
- Error rate > 10%
- Response time > 5 seconds
- Memory usage > 80%

---

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check firewall rules in Azure SQL
   - Verify connection string
   - Ensure SQL server allows Azure services

2. **Import Errors**
   - Check PYTHON_PATH
   - Verify all dependencies installed

3. **Slow Response**
   - Check App Service plan (upgrade if needed)
   - Enable Redis caching

### Logs
```bash
# Azure logs
az webapp log download \
  --name sristar-gold-assistant \
  --resource-group sristar-rg

# Stream logs live
az webapp log tail \
  --name sristar-gold-assistant \
  --resource-group sristar-rg
```

---

## Cost Estimates

| Resource | Cost (Monthly) |
|----------|-------------|
| App Service (B1) | ~₹2,500 |
| SQL Database (Basic) | ~₹1,500 |
| Bandwidth | ~₹500 |
| **Total MVP** | **~₹4,500** |

| Resource | Cost (Monthly) |
|----------|-------------|
| App Service (S1) | ~₹8,000 |
| SQL Database (Standard) | ~₹5,000 |
| Redis Cache | ~₹2,000 |
| CDN | ~₹1,500 |
| **Total Enterprise** | **~₹16,500** |
