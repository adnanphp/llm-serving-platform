


# 🚀 LLM Serving Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-✓-blue.svg)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/kubernetes-✓-blue.svg)](https://kubernetes.io/)

> Production-ready LLM serving platform with FastAPI, Ollama, Redis caching, Prometheus monitoring, and Grafana dashboards.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Docker Deployment](#docker-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Monitoring](#monitoring)
- [Performance Testing](#performance-testing)
- [Project Structure](#project-structure)
- [Contributing](#contributing)

## ✨ Features

- ✅ **FastAPI** REST API with automatic OpenAPI docs
- ✅ **Ollama Integration** - Run TinyLlama, Llama 2, Mistral on CPU
- ✅ **Redis Caching** - 100% cache hit rate under load
- ✅ **Prometheus Metrics** - Production-grade monitoring
- ✅ **Grafana Dashboards** - Real-time visualization
- ✅ **Docker Compose** - Multi-service orchestration
- ✅ **Kubernetes Ready** - Scalable deployment with HPA
- ✅ **Load Testing** - Built-in performance testing
- ✅ **Batch Processing** - Handle multiple requests efficiently

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Client / API Consumer                     │
└─────────────────────────┬───────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway                          │
│                    (FastAPI + Uvicorn)                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
┌─────────────────┐ ┌─────────────┐ ┌─────────────────────┐
│   Ollama        │ │   Redis     │ │   Prometheus        │
│  (TinyLlama)    │ │   Cache     │ │   Metrics           │
└─────────────────┘ └─────────────┘ └─────────────────────┘
                          │               │
                          ▼               ▼
                  ┌─────────────┐ ┌─────────────────────┐
                  │   Grafana   │ │   Load Balancer     │
                  │  Dashboard  │ │   (Optional)        │
                  └─────────────┘ └─────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai/) installed
- Redis (optional, falls back to no-cache)
- Docker & Docker Compose (optional)
- Kubernetes & Kind (optional)

### Local Development

```bash
# 1. Clone the repository
git clone https://github.com/adnanphp/llm-serving-platform.git
cd llm-serving-platform

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start Ollama
ollama serve

# 5. Pull a model
ollama pull tinyllama

# 6. Start Redis (optional)
redis-server --port 6380

# 7. Run the server
python app/main.py

# 8. Test it
curl http://localhost:8000/health
```

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Generate text
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is machine learning?",
    "max_tokens": 50,
    "temperature": 0.7
  }'

# Batch generation
curl -X POST http://localhost:8000/generate_batch \
  -H "Content-Type: application/json" \
  -d '[
    {"prompt": "What is Python?"},
    {"prompt": "Explain Docker"},
    {"prompt": "What is Kubernetes?"}
  ]'
```

## 📡 API Endpoints

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| `GET` | `/` | Service info | - |
| `GET` | `/health` | Health check | - |
| `GET` | `/metrics` | Prometheus metrics | - |
| `POST` | `/generate` | Generate text | `{"prompt": "...", "max_tokens": 50}` |
| `POST` | `/generate_batch` | Batch generation | `[{"prompt": "..."}, ...]` |

### Request/Response Models

**Generate Request:**
```json
{
  "prompt": "What is AI?",
  "max_tokens": 100,
  "temperature": 0.7
}
```

**Generate Response:**
```json
{
  "response": "Artificial Intelligence is...",
  "cached": false,
  "time_ms": 234.56,
  "tokens_used": 47,
  "model": "tinyllama"
}
```

## 🐳 Docker Deployment

### Using Docker Compose

```bash
# Build and start all services
docker-compose -f docker/docker-compose.yml up -d

# Check status
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Scale to multiple instances
docker-compose -f docker/docker-compose.yml up -d --scale llm-server=3

# Stop all services
docker-compose -f docker/docker-compose.yml down
```

### Docker Services

| Service | Port | Description |
|---------|------|-------------|
| llm-server | 8000 | FastAPI LLM server |
| redis | 6379 | Cache layer |
| prometheus | 9090 | Metrics collection |
| grafana | 3000 | Visualization dashboard |

### Build Custom Image

```bash
# Build image
docker build -t llm-server:latest -f docker/Dockerfile .

# Run container
docker run -p 8000:8000 llm-server:latest
```

## ☸️ Kubernetes Deployment

### With Kind (Local Development)

```bash
# 1. Create Kind cluster
kind create cluster --name llm-cluster --config kind-config.yaml

# 2. Load Docker image
kind load docker-image llm-server:latest --name llm-cluster

# 3. Deploy to Kubernetes
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml

# 4. Check deployment
kubectl get pods
kubectl get services
kubectl get hpa

# 5. Port-forward for testing
kubectl port-forward service/llm-service 8000:80

# 6. Test
curl http://localhost:8000/health
```

### Kubernetes Manifests

**Deployment (`k8s/deployment.yaml`):**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: llm-server
spec:
  replicas: 2
  selector:
    matchLabels:
      app: llm-server
  template:
    metadata:
      labels:
        app: llm-server
    spec:
      containers:
      - name: llm-server
        image: llm-server:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        env:
        - name: REDIS_HOST
          value: "redis-service"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
```

### Scaling Kubernetes

```bash
# Manual scaling
kubectl scale deployment llm-server --replicas=5

# Horizontal Pod Autoscaler
kubectl get hpa
kubectl describe hpa llm-server-hpa

# Rollback
kubectl rollout undo deployment/llm-server
```

## 📊 Monitoring

### Prometheus Metrics

Access metrics at: `http://localhost:9090`

**Available Metrics:**
- `llm_requests_total` - Total requests by model and endpoint
- `llm_tokens_generated` - Total tokens generated
- `llm_latency_seconds` - Response latency histogram
- `llm_active_requests` - Currently active requests
- `llm_cache_hits_total` - Cache hit count

### Grafana Dashboard

Access Grafana at: `http://localhost:3000`
- Username: `admin`
- Password: `admin`

**Key Dashboards:**
- Request rate and latency
- Cache hit ratio
- Tokens per second
- System resource usage

## 🏋️ Performance Testing

### Run Load Tests

```bash
# Install test dependencies
pip install aiohttp

# Run load tests
python tests/load_test.py
```

### Test Results

| Concurrency | Avg Latency | Cache Hit Rate | Tokens |
|-------------|-------------|----------------|--------|
| 1 | 561ms | 60% | 600 |
| 5 | 277ms | 95% | 600 |
| 10 | 22ms | 100% | 600 |

## 📁 Project Structure

```
llm-serving-platform/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── cache.py         # Redis cache layer
│   ├── metrics.py       # Prometheus metrics
│   └── models.py        # Pydantic models
├── docker/
│   ├── Dockerfile       # Docker build file
│   └── docker-compose.yml
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── hpa.yaml
│   └── ingress.yaml
├── prometheus/
│   └── prometheus.yml
├── tests/
│   ├── test_server.py   # API tests
│   └── load_test.py     # Performance tests
├── requirements.txt
├── .gitignore
└── README.md
```

## 🔧 Troubleshooting

### Redis Connection Issues
```bash
# Check if Redis is running
redis-cli ping

# Start Redis on different port
redis-server --port 6380

# Update app/main.py
cache = LLMCache(host='localhost', port=6380)
```

### Kind Cluster Issues
```bash
# Delete and recreate
kind delete cluster --name llm-cluster
kind create cluster --name llm-cluster --image kindest/node:v1.26.3
```

### Ollama Not Responding
```bash
# Check Ollama status
ollama list
ollama serve

# Pull model again
ollama pull tinyllama
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [Ollama](https://ollama.ai/)
- [Prometheus](https://prometheus.io/)
- [Grafana](https://grafana.com/)
- [Kind](https://kind.sigs.k8s.io/)

## 📧 Contact

- GitHub: [@yourusername](https://github.com/adnanphp)


---

