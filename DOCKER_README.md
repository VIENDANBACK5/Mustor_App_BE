# 🐳 Docker Setup cho Chatbot API

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+

## 🚀 Quick Start

### 1. Cấu hình Environment Variables

Đầu tiên, tạo file `.env` từ template hoặc cập nhật file `.env` hiện có:

```bash
# Copy từ example
cp .env.example .env

# Hoặc chỉnh sửa .env hiện có
nano .env
```

**Bắt buộc phải cấu hình:**
```bash
# OpenAI API
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-3.5-turbo

# Spotify API
SPOTIFY_CLIENT_ID=your-spotify-client-id-here
SPOTIFY_CLIENT_SECRET=your-spotify-client-secret-here
```

### 2. Build và Run

```bash
# Build image
docker-compose build

# Start service
docker-compose up -d

# Xem logs
docker-compose logs -f chatbot

# Stop service
docker-compose down
```

### 3. Truy cập

- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/re-docs
- **Health Check**: http://localhost:8000/api/health

## 🔧 Commands

### Build và Deploy

```bash
# Build lại image khi có thay đổi
docker-compose build --no-cache

# Restart service
docker-compose restart chatbot

# Xem status
docker-compose ps

# Xem logs real-time
docker-compose logs -f chatbot

# Stop và xóa containers
docker-compose down

# Stop và xóa cả volumes
docker-compose down -v
```

### Development Mode

Với docker-compose.yml hiện tại, code được mount vào container nên thay đổi sẽ tự động reload (nhờ `--reload` flag).

```bash
# Start với hot reload
docker-compose up

# Chỉnh sửa code trong ./app/
# Container sẽ tự động restart
```

### Production Mode

Tạo `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  chatbot:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: chatbot_api_prod
    restart: always
    env_file:
      - .env
    ports:
      - "8000:8000"
    command: [
      "uvicorn", 
      "app.main:app", 
      "--host", "0.0.0.0", 
      "--port", "8000",
      "--workers", "4"
    ]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Run production:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🐞 Debugging

### Xem logs chi tiết
```bash
docker-compose logs -f --tail=100 chatbot
```

### Vào trong container
```bash
docker exec -it chatbot_api bash

# Trong container, có thể:
python -c "from app.core.config import settings; print(settings.OPENAI_API_KEY[:10])"
```

### Check health
```bash
# Từ host
curl http://localhost:8000/api/health

# Hoặc từ trong container
docker exec chatbot_api curl http://localhost:8000/api/health
```

### Test API từ container
```bash
docker exec -it chatbot_api bash

# Trong container:
curl -X POST "http://localhost:8000/api/chatbot/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'
```

## 📊 Docker Image Size

Với Dockerfile tối ưu (sử dụng `python:3.12.3-slim`):
- Base image: ~150MB
- Sau khi cài dependencies: ~500-600MB
- Total: ~600-700MB

## 🔒 Security Best Practices

### 1. Không commit .env vào git
```bash
# Đảm bảo .env trong .gitignore
echo ".env" >> .gitignore
```

### 2. Sử dụng Docker secrets (production)
```yaml
services:
  chatbot:
    secrets:
      - openai_api_key
      - spotify_client_id
      - spotify_client_secret

secrets:
  openai_api_key:
    external: true
  spotify_client_id:
    external: true
  spotify_client_secret:
    external: true
```

### 3. Run as non-root user
Thêm vào Dockerfile:
```dockerfile
RUN useradd -m -u 1000 chatbot
USER chatbot
```

## 🚀 Deployment

### Deploy lên VPS/Server

```bash
# 1. Copy code lên server
scp -r chatbot_app/ user@server:/path/to/app/

# 2. SSH vào server
ssh user@server

# 3. Di chuyển vào thư mục
cd /path/to/app/chatbot_app/

# 4. Cấu hình .env
nano .env

# 5. Build và run
docker-compose up -d

# 6. Check logs
docker-compose logs -f
```

### Sử dụng với Nginx (Reverse Proxy)

Nginx config:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Deploy lên Cloud (AWS ECS, Google Cloud Run, etc.)

```bash
# Build image với tag
docker build -t chatbot-api:v1.0 .

# Tag cho registry
docker tag chatbot-api:v1.0 your-registry/chatbot-api:v1.0

# Push to registry
docker push your-registry/chatbot-api:v1.0
```

## 🔄 CI/CD Example (GitHub Actions)

`.github/workflows/docker-build.yml`:
```yaml
name: Build and Push Docker Image

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    
    - name: Build Docker image
      run: |
        cd chatbot_app
        docker build -t chatbot-api:latest .
    
    - name: Test
      run: |
        docker run -d -p 8000:8000 --name test-container chatbot-api:latest
        sleep 10
        curl -f http://localhost:8000/api/health
```

## 📝 Environment Variables Reference

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | ✅ | OpenAI API key | - |
| `OPENAI_MODEL` | ❌ | OpenAI model to use | `gpt-3.5-turbo` |
| `SPOTIFY_CLIENT_ID` | ✅ | Spotify Client ID | - |
| `SPOTIFY_CLIENT_SECRET` | ✅ | Spotify Client Secret | - |
| `PROJECT_NAME` | ❌ | Project name | `FASTAPI_BASE` |
| `DEBUG` | ❌ | Debug mode | `true` |
| `API_PREFIX` | ❌ | API prefix path | `/api` |
| `API_VERSION` | ❌ | Active API version | `v1` |
| `BACKEND_CORS_ORIGINS` | ❌ | CORS origins | `["*"]` |

## ❓ Troubleshooting

### Container không start được
```bash
# Check logs
docker-compose logs chatbot

# Check container status
docker-compose ps

# Rebuild image
docker-compose build --no-cache
docker-compose up -d
```

### Connection refused errors
```bash
# Kiểm tra port đã được expose chưa
docker ps

# Kiểm tra firewall
sudo ufw status
sudo ufw allow 8000
```

### API keys không hoạt động
```bash
# Verify .env được mount đúng
docker exec chatbot_api cat /app/.env | grep OPENAI

# Check environment trong container
docker exec chatbot_api env | grep OPENAI
```

### Memory issues
```bash
# Giới hạn memory trong docker-compose.yml
services:
  chatbot:
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M
```

## 🎯 Next Steps

1. ✅ Setup `.env` với API keys
2. ✅ Build và test local: `docker-compose up`
3. ✅ Test API endpoints
4. ✅ Configure reverse proxy nếu cần
5. ✅ Deploy lên production server
6. ✅ Setup monitoring và logging

## 📚 Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
