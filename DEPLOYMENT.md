# Deployment Guide

## Deploying to Render

### Prerequisites
- GitHub account
- Render account (https://render.com)
- OpenAI API key

### Steps

#### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/rag-pipeline-optimizer.git
git push -u origin main
```

#### 2. Deploy Backend on Render

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: rag-optimizer-backend
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: Free or Starter

5. Add Environment Variables:
   - `OPENAI_API_KEY`: your_openai_key
   - `COHERE_API_KEY`: your_cohere_key (optional)
   - `ENVIRONMENT`: production

6. Click "Create Web Service"

#### 3. Deploy Frontend on Render

1. Click "New +" → "Web Service"
2. Connect same repository
3. Configure:
   - **Name**: rag-optimizer-frontend
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run frontend/app.py --server.port $PORT --server.address 0.0.0.0`
   - **Instance Type**: Free or Starter

4. Add Environment Variable:
   - `BACKEND_URL`: https://rag-optimizer-backend.onrender.com

5. Click "Create Web Service"

### Using Docker on Render

Alternatively, deploy using Docker:

1. Create `render.yaml`:
```yaml
services:
  - type: web
    name: rag-optimizer
    env: docker
    dockerfilePath: ./Dockerfile
    envVars:
      - key: OPENAI_API_KEY
        sync: false
      - key: PORT
        value: 10000
```

2. Push to GitHub and connect to Render

## Other Deployment Options

### AWS EC2
```bash
# SSH into EC2 instance
ssh -i key.pem ubuntu@your-ec2-ip

# Clone repository
git clone https://github.com/yourusername/rag-pipeline-optimizer.git
cd rag-pipeline-optimizer

# Setup
./setup.sh

# Run with Docker
docker-compose up -d
```

### Google Cloud Run
```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/rag-optimizer

# Deploy
gcloud run deploy rag-optimizer \
  --image gcr.io/PROJECT_ID/rag-optimizer \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Heroku
```bash
# Login
heroku login

# Create app
heroku create rag-optimizer

# Set environment variables
heroku config:set OPENAI_API_KEY=your_key

# Deploy
git push heroku main
```

## Production Considerations

1. **Security**:
   - Use environment variables for all secrets
   - Enable HTTPS
   - Add authentication for production use

2. **Scaling**:
   - Use managed databases for document storage
   - Implement caching (Redis)
   - Use load balancers for high traffic

3. **Monitoring**:
   - Add logging (e.g., Sentry)
   - Set up health checks
   - Monitor API usage and costs

4. **Database**:
   - Replace in-memory storage with PostgreSQL
   - Use managed vector databases (Pinecone, Weaviate)
