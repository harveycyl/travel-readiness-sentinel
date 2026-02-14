#!/bin/bash
# Service Health Check Script
# Verifies all Docker Compose services are running correctly

set -e

echo "🔍 Verifying Docker Compose Services..."
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if docker-compose is running
if ! docker-compose ps | grep -q "Up"; then
    echo -e "${RED}❌ No services running. Start with: docker-compose up -d${NC}"
    exit 1
fi

echo "1. Checking Python API..."
if curl -f -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}   ✅ API is healthy${NC}"
else
    echo -e "${RED}   ❌ API not responding${NC}"
fi

echo ""
echo "2. Checking Ollama service..."
if curl -f -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}   ✅ Ollama is running${NC}"
    
    # Check if models are loaded
    MODELS=$(curl -s http://localhost:11434/api/tags | grep -o '"name":"[^"]*"' | wc -l)
    if [ "$MODELS" -gt 0 ]; then
        echo -e "${GREEN}   ✅ Found $MODELS model(s) loaded${NC}"
    else
        echo -e "${YELLOW}   ⚠️  No models loaded. Run: ollama pull llama3.1${NC}"
    fi
else
    echo -e "${RED}   ❌ Ollama not responding${NC}"
fi

echo ""
echo "3. Checking service connectivity..."
docker-compose ps

echo ""
echo -e "${GREEN}✅ Health check complete!${NC}"
