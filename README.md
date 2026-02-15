# 🧳 Travel Readiness Sentinel

> **An intelligent API that validates travel itineraries to prevent booking errors with AI-powered text extraction**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-53%20Passing-brightgreen.svg)](tests/)
[![AI](https://img.shields.io/badge/AI-Ollama%20%7C%20Azure%20OpenAI-purple.svg)](https://ollama.ai/)
[![MCP](https://img.shields.io/badge/MCP-Compatible-orange.svg)](https://modelcontextprotocol.io/)

---

## 💡 What Does This Do?

Ever booked a flight that departs **before** your hotel checkout? Or arrived at your destination **after** your hotel check-in time? This API automatically catches these mistakes **before** you book.

**Real-world problem it solves:**
- ✅ Validates flight dates match hotel reservations
- ✅ Ensures your hotel covers your entire trip
- ✅ Checks you have a flight home on your last day
- ✅ Prevents costly booking errors

---

## 🎯 Why I Built This

This project demonstrates my ability to build **production-ready backend systems** with:
- Modern Python web frameworks (FastAPI)
- RESTful API design
- Docker containerization
- Automated testing
- Production observability (logging, metrics)
- Clean code architecture

---

## 📸 See It In Action

### Interactive API Documentation
![API Documentation](.github/images/validation-success.png)
*Swagger UI with automatic validation and request tracing*

### Real-Time Monitoring
![Metrics Dashboard](.github/images/metrics-endpoint.png)
*Prometheus metrics for production monitoring*

---

## 🚀 Quick Start

### Try It Yourself (2 minutes)

```bash
# 1. Clone and start with Docker
git clone https://github.com/harveycyl/travel-readiness-sentinel.git
cd travel-readiness-sentinel
cd infrastructure/docker
docker-compose up

# 2. Open your browser
open http://localhost:8000/docs

# 3. Try the /validate endpoint with sample data
```

That's it! The interactive docs let you test the API directly in your browser.

---

## 🛠️ Technical Highlights

### **Backend Skills Demonstrated**

| Skill | Implementation |
|-------|---------------|
| **API Development** | FastAPI with 5 REST endpoints, auto-generated OpenAPI docs |
| **Data Validation** | Pydantic models with custom business logic validators |
| **Testing** | 53 automated tests (100% pass rate), pytest framework |
| **Containerization** | Multi-stage Docker build, docker-compose orchestration |
| **Observability** | Structured JSON logging, Prometheus metrics, request tracing |
| **Code Quality** | Type hints, modular architecture, abstract base classes |

### **Architecture**

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│      FastAPI Application        │
│  ┌──────────────────────────┐   │
│  │  Logging Middleware      │   │ ← Request tracing
│  └──────────────────────────┘   │ 
│  ┌──────────────────────────┐   │
│  │  Validation Engine       │   │ ← Business logic
│  └──────────────────────────┘   │
│  ┌──────────────────────────┐   │
│  │  Metrics Collection      │   │ ← Prometheus
│  └──────────────────────────┘   │
└─────────────────────────────────┘
```

---

## Features

- ✅ **Date Alignment Validation** - Ensures flights match hotel bookings
- ✅ **Accommodation Coverage** - Verifies hotel covers entire trip duration
- 🛫 **Exit Strategy Check** - Validates departure timing against trip end
- ✅ **Multiple Input Formats** - Excel (.xlsx) and YAML (.yaml)
- 🌐 **REST API** - FastAPI-powered endpoints with OpenAPI documentation
- 🤖 **AI-Powered Extraction** - Extract travel info from unstructured text (emails, messages) using local LLM
- ✅ **File Upload Support** - Direct file validation via API
- 📝 **Structured Output** - Clear pass/fail results with detailed messages
- 🐳 **Docker Ready** - Containerized deployment with Docker Compose

---

## 🤖 AI-Powered Features

### Overview
This project demonstrates a **local-first AI architecture** with enterprise cloud compatibility - develop locally for $0, deploy to Azure OpenAI in production with zero code changes.

---

### 1. 📝 LLM Text Extraction

Extract structured travel data from **unstructured text** (emails, messages, notes) using local LLM:

**Example Request:**
```bash
curl -X POST http://localhost:8000/ai/extract-and-validate \
  -H "Content-Type: application/json" \
  -d '{"text": "Flying to Tokyo March 15, returning March 25. Hotel March 15-25. US passport."}'
```

**Response:**
```json
{
  "extraction": {
    "destination": "Tokyo",
    "departure_date": "2026-03-15",
    "return_date": "2026-03-25",
    "confidence": 1.0
  },
  "validation": {
    "total_checks": 3,
    "passed_checks": 3,
    "checks": [
      {"check_name": "Arrival Date Alignment", "passed": true},
      {"check_name": "Full Accommodation Coverage", "passed": true},
      {"check_name": "Exit Strategy Alignment", "passed": true}
    ]
  }
}
```

**How it works:**
1. Text → LLM (Ollama/Azure OpenAI)
2. LLM → Structured Pydantic model (via Instructor)
3. Structured data → Existing validation engine

---

### 2. 🔌 MCP Server Integration

**Model Context Protocol** allows AI assistants (like Claude Desktop) to use this validation logic as a tool.

**Setup with Claude Desktop:**

1. Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "travel-validator": {
      "command": "docker",
      "args": ["exec", "-i", "trs-mcp-server", "node", "dist/index.js"]
    }
  }
}
```

2. Restart Claude Desktop

3. Ask Claude: *"I'm flying from NYC to Paris on May 1st, returning May 10th. Hotel is May 2-9. Is this valid?"*

Claude will invoke the `validate_travel_plans` tool and provide real validation results!

**What's MCP?**
- Protocol for connecting AI assistants to external tools/APIs
- Developed by Anthropic
- Enables AI agents to perform real-world actions

---

### 3. 💰 Swappable AI Backend

**Zero-cost local development**, seamless cloud production:

| Environment | LLM Provider | Cost | Configuration |
|-------------|--------------|------|---------------|
| **Local Dev** | Ollama (Llama 3.1:8b) | $0 | `LLM_BASE_URL=http://ollama:11434/v1` |
| **Production** | Azure OpenAI (GPT-4) | Pay-per-use | `LLM_BASE_URL=https://<resource>.openai.azure.com/` |

**No code changes required** - just update environment variables!

```bash
# Local development
LLM_BASE_URL=http://ollama:11434/v1
LLM_MODEL_NAME=llama3.1:8b

# Production
LLM_BASE_URL=https://my-openai.openai.azure.com/
LLM_MODEL_NAME=gpt-4o
LLM_API_KEY=<azure-key>
```

---

## 🧪 Testing

Comprehensive test coverage across all layers:

```bash
pytest tests/ -v

# Results: 53 tests, 100% passing
# ✅ Unit tests (models, validation logic)
# ✅ Integration tests (API endpoints)
# ✅ End-to-end tests (full workflows)
```

---

## 📖 API Endpoints

| Endpoint | Purpose | Example |
|----------|---------|---------|
| `POST /ai/extract-and-validate` | **AI**: Extract from text + validate | Unstructured text → validation results |
| `POST /validate` | Validate JSON itinerary | Returns validation results |
| `POST /upload` | Validate Excel/YAML file | Accepts file upload |
| `GET /health` | Service health check | Returns operational status |
| `GET /metrics` | Prometheus metrics | Request counts, latency, errors |
| `GET /docs` | Interactive documentation | Swagger UI |

---

## 💻 Technology Stack

**AI Layer:**
- Ollama (local LLM runtime)
- Instructor (structured LLM outputs)
- OpenAI Python client (LLM integration)
- @modelcontextprotocol/sdk (MCP protocol)
- Node.js / TypeScript (MCP server)

**Core:**
- Python 3.9+
- FastAPI (async web framework)
- Pydantic (data validation)
- Uvicorn (ASGI server)

**Observability:**
- Prometheus (metrics)
- Structured JSON logging
- Request tracing

**Development:**
- pytest (testing)
- Docker & Docker Compose
- Type hints throughout

---

## 🎓 What I Learned

Building this project taught me:

1. **API Design** - How to design intuitive, RESTful endpoints
2. **Data Validation** - Implementing business logic vs schema validation
3. **Production Readiness** - Logging, metrics, health checks, error handling
4. **Testing Strategy** - Unit, integration, and end-to-end test patterns
5. **Containerization** - Multi-stage Docker builds, optimization
6. **Code Organization** - Clean architecture with separation of concerns

---

## 🚢 Deployment

### Local Development
```bash
python -m uvicorn src.api:app --reload
```

### Production (Docker)
```bash
docker build -t trs-api .
docker run -p 8000:8000 \
  -e LOG_FORMAT=json \
  -e ENABLE_METRICS=true \
  trs-api
```

### Kubernetes (Production Deployment)
```bash
# Development environment (1 replica, local Ollama)
kubectl apply -k infrastructure/kubernetes/overlays/dev

# Production environment (3 replicas, Azure OpenAI)
kubectl apply -k infrastructure/kubernetes/overlays/prod
```

### Cloud Infrastructure (Terraform)
```bash
# Provision Azure AKS cluster
cd infrastructure/terraform/environments/prod
terraform init
terraform apply

# Get cluster credentials
az aks get-credentials --resource-group travel-sentinel-prod-rg --name travel-sentinel-prod-aks
```

### Cloud Platforms
Works with: AWS EKS, Azure AKS, Google GKE, AWS ECS, Google Cloud Run, Azure Container Instances, Railway, Render

**See**: `infrastructure/README.md` for detailed deployment guide

---

## 📁 Project Structure

```
travel-readiness-sentinel/
├── services/                # Application Services
│   ├── api/                 # Python FastAPI Service
│   │   ├── src/
│   │   │   ├── core/        #   - Validation engine & Models
│   │   │   ├── models/      #   - Pydantic schemas
│   │   │   ├── services/    #   - LLM integration service
│   │   │   └── api.py       #   - API endpoints
│   │   ├── tests/           #   - Python tests
│   │   ├── Dockerfile       #   - API container
│   │   └── requirements.txt #   - Python dependencies
│   │
│   └── mcp-server/          # MCP Protocol Server (Node.js)
│       ├── src/
│       │   ├── index.ts     #   - MCP server entry point
│       │   ├── tools/       #   - Tool definitions
│       │   └── clients/     #   - Python API client
│       ├── tests/           #   - TypeScript integration tests
│       ├── Dockerfile       #   - MCP container
│       └── package.json     #   - Node.js dependencies
│
├── infrastructure/          # Deployment & IaC
│   ├── docker/
│   │   └── docker-compose.yml  # Local development stack
│   ├── kubernetes/          # K8s manifests (coming soon)
│   └── terraform/           # Cloud infrastructure (coming soon)
│
├── scripts/                 # Utility scripts
├── examples/                # Sample data
│   ├── llm/                 #   - Text extraction examples
│   └── files/               #   - Excel/YAML examples
└── README.md                # This file
```

---

## 🤝 Contact

**Harvey Lam**
- 💼 GitHub: [@harveycyl](https://github.com/harveycyl)

---

## 📄 License

MIT License - feel free to use this project as a reference or starting point for your own work.

---

<div align="center">

**Built with ❤️ to demonstrate production-grade Python development**

*This project showcases real-world backend engineering skills applicable to any API-driven application*

</div>
