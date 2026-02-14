# 🧳 Travel Readiness Sentinel

> **An intelligent API that validates travel itineraries to prevent booking errors**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-53%20Passing-brightgreen.svg)](tests/)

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

## 🤖 AI Capabilities

### 1. Swappable AI Backend
The system features a **zero-cost local development** pattern that seamlessly switches to enterprise cloud providers for production.

- **Local**: Uses **Ollama** (Llama 3) for free, private, local testing.
- **Production**: Switches to **Azure OpenAI** (GPT-4) via environment variables.
- **No Code Changes**: The `LLMService` abstraction handles the switch automatically.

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
| `GET /health` | Service health check | Returns operational status |
| `GET /metrics` | Prometheus metrics | Request counts, latency, errors |
| `POST /validate` | Validate JSON itinerary | Returns validation results |
| `POST /upload` | Validate Excel/YAML file | Accepts file upload |
| `GET /docs` | Interactive documentation | Swagger UI |

---

## 💻 Technology Stack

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

### Cloud Platforms
Works with: AWS ECS, Google Cloud Run, Azure Container Instances, Railway, Render

---

## 📁 Project Structure

```
travel-readiness-sentinel/
├── src/                     # Python FastAPI (Core Logic)
│   ├── api.py               #   - API endpoints
│   ├── core/                #   - Validation engine & Models
│   └── services/            #   - LLM integration service
├── tests/                   # Automated Python tests
├── scripts/                 # Utility scripts
├── examples/                # Sample data (LLM & Files)
├── docs/                    # Architecture documentation
├── Dockerfile               # Python API container
└── docker-compose.yml       # Unified local stack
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
