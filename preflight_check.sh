#!/bin/bash

# Pre-flight checklist for Chatbot API
echo "🔍 Pre-flight Checklist - Chatbot API"
echo "======================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

checks_passed=0
checks_failed=0

# Function to check
check() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ $1${NC}"
        ((checks_passed++))
    else
        echo -e "${RED}❌ $1${NC}"
        ((checks_failed++))
    fi
}

# 1. Check Docker
echo "1. Checking Docker..."
docker --version > /dev/null 2>&1
check "Docker is installed"

docker-compose --version > /dev/null 2>&1
check "Docker Compose is installed"
echo ""

# 2. Check files
echo "2. Checking required files..."
[ -f Dockerfile ] && echo -e "${GREEN}✅ Dockerfile exists${NC}" || echo -e "${RED}❌ Dockerfile missing${NC}"
[ -f docker-compose.yml ] && echo -e "${GREEN}✅ docker-compose.yml exists${NC}" || echo -e "${RED}❌ docker-compose.yml missing${NC}"
[ -f .dockerignore ] && echo -e "${GREEN}✅ .dockerignore exists${NC}" || echo -e "${RED}❌ .dockerignore missing${NC}"
[ -f Makefile ] && echo -e "${GREEN}✅ Makefile exists${NC}" || echo -e "${RED}❌ Makefile missing${NC}"
[ -f requirements.txt ] && echo -e "${GREEN}✅ requirements.txt exists${NC}" || echo -e "${RED}❌ requirements.txt missing${NC}"
echo ""

# 3. Check .env
echo "3. Checking .env configuration..."
if [ -f .env ]; then
    echo -e "${GREEN}✅ .env file exists${NC}"
    
    source .env
    
    # Check OpenAI
    if [ -n "$OPENAI_API_KEY" ] && [ "$OPENAI_API_KEY" != "your_openai_api_key_here" ]; then
        echo -e "${GREEN}✅ OPENAI_API_KEY is configured${NC}"
    else
        echo -e "${RED}❌ OPENAI_API_KEY is NOT configured${NC}"
        echo -e "${YELLOW}   → Edit .env and add your OpenAI API key${NC}"
    fi
    
    # Check Spotify
    if [ -n "$SPOTIFY_CLIENT_ID" ] && [ "$SPOTIFY_CLIENT_ID" != "your_spotify_client_id_here" ]; then
        echo -e "${GREEN}✅ SPOTIFY_CLIENT_ID is configured${NC}"
    else
        echo -e "${RED}❌ SPOTIFY_CLIENT_ID is NOT configured${NC}"
        echo -e "${YELLOW}   → Edit .env and add your Spotify Client ID${NC}"
    fi
    
    if [ -n "$SPOTIFY_CLIENT_SECRET" ] && [ "$SPOTIFY_CLIENT_SECRET" != "your_spotify_client_secret_here" ]; then
        echo -e "${GREEN}✅ SPOTIFY_CLIENT_SECRET is configured${NC}"
    else
        echo -e "${RED}❌ SPOTIFY_CLIENT_SECRET is NOT configured${NC}"
        echo -e "${YELLOW}   → Edit .env and add your Spotify Client Secret${NC}"
    fi
else
    echo -e "${RED}❌ .env file does NOT exist${NC}"
    echo -e "${YELLOW}   → Run: cp .env.example .env${NC}"
    echo -e "${YELLOW}   → Then edit .env and add your API keys${NC}"
fi
echo ""

# 4. Check Docker daemon
echo "4. Checking Docker daemon..."
docker ps > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Docker daemon is running${NC}"
else
    echo -e "${RED}❌ Docker daemon is NOT running${NC}"
    echo -e "${YELLOW}   → Start Docker service${NC}"
fi
echo ""

# 5. Check port 8000
echo "5. Checking port 8000..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}⚠️  Port 8000 is already in use${NC}"
    echo -e "${YELLOW}   → Stop the process or use different port${NC}"
    lsof -i :8000 | grep LISTEN
else
    echo -e "${GREEN}✅ Port 8000 is available${NC}"
fi
echo ""

# 6. Check app structure
echo "6. Checking application structure..."
[ -d app ] && echo -e "${GREEN}✅ app/ directory exists${NC}" || echo -e "${RED}❌ app/ directory missing${NC}"
[ -f app/main.py ] && echo -e "${GREEN}✅ app/main.py exists${NC}" || echo -e "${RED}❌ app/main.py missing${NC}"
[ -d app/api/v1 ] && echo -e "${GREEN}✅ app/api/v1/ exists${NC}" || echo -e "${RED}❌ app/api/v1/ missing${NC}"
[ -f app/services/srv_chatbot.py ] && echo -e "${GREEN}✅ srv_chatbot.py exists${NC}" || echo -e "${RED}❌ srv_chatbot.py missing${NC}"
[ -f app/services/srv_spotify.py ] && echo -e "${GREEN}✅ srv_spotify.py exists${NC}" || echo -e "${RED}❌ srv_spotify.py missing${NC}"
echo ""

# Summary
echo "======================================"
echo "📊 Summary:"
echo ""

all_ready=true

# Check critical items
if [ ! -f .env ]; then
    all_ready=false
fi

if [ -f .env ]; then
    source .env
    if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" == "your_openai_api_key_here" ]; then
        all_ready=false
    fi
    if [ -z "$SPOTIFY_CLIENT_ID" ] || [ "$SPOTIFY_CLIENT_ID" == "your_spotify_client_id_here" ]; then
        all_ready=false
    fi
    if [ -z "$SPOTIFY_CLIENT_SECRET" ] || [ "$SPOTIFY_CLIENT_SECRET" == "your_spotify_client_secret_here" ]; then
        all_ready=false
    fi
fi

if ! docker --version > /dev/null 2>&1; then
    all_ready=false
fi

if $all_ready; then
    echo -e "${GREEN}✅ All checks passed! Ready to launch!${NC}"
    echo ""
    echo "🚀 To start the application:"
    echo "   ./docker_start.sh"
    echo "   OR"
    echo "   make up"
    echo "   OR"
    echo "   docker-compose up -d"
else
    echo -e "${RED}❌ Some checks failed. Please fix the issues above.${NC}"
    echo ""
    echo "📝 Common fixes:"
    echo "   1. Install Docker: https://docs.docker.com/get-docker/"
    echo "   2. Configure .env: cp .env.example .env && nano .env"
    echo "   3. Get API keys:"
    echo "      - OpenAI: https://platform.openai.com/api-keys"
    echo "      - Spotify: https://developer.spotify.com/dashboard"
fi

echo ""
echo "======================================"
