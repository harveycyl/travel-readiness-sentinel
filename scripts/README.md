# Scripts Directory

This directory contains automation and utility scripts for the Travel Readiness Sentinel project.

## Available Scripts

### Development Utilities

#### `benchmark_llm.py`
Evaluates performance of local LLM models on your Mac.

**Usage**:
```bash
./venv/bin/python scripts/benchmark_llm.py
```

**What it does**:
- Tests multiple Ollama models (llama3.2, llama3.1, mistral)
- Measures latency and tokens per second
- Validates JSON output quality
- Provides model recommendations based on your hardware

**Requirements**: Ollama must be running (`ollama serve`)

---

#### `verify_services.sh`
Health check script for Docker Compose services.

**Usage**:
```bash
./scripts/verify_services.sh
```

**What it checks**:
- Python API health endpoint
- Ollama service availability
- Loaded models count
- Service status overview

**Use case**: Run after `docker-compose up` to verify everything started correctly

---

## Adding New Scripts

When adding scripts to this directory:

1. **Make them executable**: `chmod +x scripts/your_script.sh`
2. **Add shebang**: Start with `#!/bin/bash` or `#!/usr/bin/env python3`
3. **Document here**: Add a section above explaining what it does
4. **Keep focused**: One script, one purpose

## Best Practices

- ✅ Use for automation, testing, and development utilities
- ✅ Make scripts idempotent (safe to run multiple times)
- ✅ Add error handling and helpful output
- ❌ Don't put application logic here (use `src/`)
- ❌ Don't commit secrets (use `.env` files)
