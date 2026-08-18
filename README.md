# ML Model Serving System

A production-ready machine learning model serving system that deploys a pretrained ResNet50 image classification model as a REST API. Complete with containerization, Kubernetes orchestration, monitoring, and CI/CD pipelines.

## What You Get

- **FastAPI REST API** with async endpoints and automatic OpenAPI docs
- **PyTorch ResNet50** pretrained on ImageNet for image classification
- **Docker** containerization with multi-stage builds and optimized layers
- **Kubernetes** manifests with 3-replica deployment and auto-scaling
- **Prometheus + Grafana** monitoring stack with custom dashboards
- **GitHub Actions** CI/CD pipeline for testing and deployment
- **Comprehensive test suite** with 80%+ code coverage

## Architecture

```
┌─────────────────────────────┐
│    Client Requests          │
└────────────┬────────────────┘
             ↓
┌─────────────────────────────┐
│  Load Balancer / Ingress    │
└────────────┬────────────────┘
             │
    ┌────────┼────────┐
    ↓        ↓        ↓
┌────────┐ ┌────────┐ ┌────────┐
│API Pod1│ │API Pod2│ │API Pod3│
│ResNet50│ │ResNet50│ │ResNet50│
│Metrics │ │Metrics │ │Metrics │
└────────┘ └────────┘ └────────┘
    │        │        │
    └────────┼────────┘
             ↓
┌─────────────────────────────┐
│ Prometheus + Grafana        │
│ (Metrics & Dashboards)      │
└─────────────────────────────┘
```

**Stack:**
- API: FastAPI + Uvicorn (async Python web framework)
- Model: PyTorch ResNet50 (deep neural network)
- Container: Docker with multi-stage builds
- Orchestration: Kubernetes with HPA (horizontal pod autoscaling)
- Monitoring: Prometheus (metrics collection) + Grafana (visualization)
- CI/CD: GitHub Actions (build → test → push → deploy)

## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
python -m uvicorn src.api:app --reload

# Test it
curl http://localhost:8000/health
curl -F "file=@image.jpg" http://localhost:8000/predict/file
```

### With Docker Compose

```bash
# Start all services (API + Prometheus + Grafana)
docker-compose up

# API: http://localhost:8000
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000 (admin/admin)
```

### In Kubernetes

```bash
# Deploy to cluster
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/

# Check deployment
kubectl get pods -n model-serving
kubectl logs -n model-serving -l app=model-api

# Port forward for testing
kubectl port-forward -n model-serving svc/model-api 8000:8000
```

## API Endpoints

All endpoints return JSON. Full API docs at `http://localhost:8000/docs` (Swagger).

### Health & Status

- **GET** `/health` - Health check (Kubernetes liveness probe)
- **GET** `/ready` - Readiness check (Kubernetes readiness probe)
- **GET** `/metrics` - Prometheus metrics export
- **GET** `/model/info` - Model details and supported classes

### Prediction

- **POST** `/predict/file` - Classify image from file upload
  - Form data: `file` (multipart/form-data, image file)
  - Returns: Top-K predictions with class names and confidence scores

- **POST** `/predict/url` - Classify image from URL
  - JSON body: `{"url": "https://..."}`
  - Returns: Top-K predictions with class names and confidence scores

### Info

- **GET** `/` - API information and links
- **GET** `/docs` - Swagger UI documentation
- **GET** `/redoc` - ReDoc documentation

## Project Structure

```
src/
  api.py         - FastAPI application (370 lines)
  model.py       - Model loading and inference (237 lines)
  config.py      - Configuration management (109 lines)
  utils.py       - Image preprocessing utilities (258 lines)

tests/
  test_api.py    - API endpoint tests
  test_model.py  - Model inference tests
  test_utils.py  - Utility function tests
  conftest.py    - Pytest fixtures

kubernetes/
  deployment.yaml  - Pod deployment with 3 replicas
  service.yaml     - Load balancer + node port services
  hpa.yaml         - Auto-scaling rules (3-10 pods)
  configmap.yaml   - Configuration constants
  namespace.yaml   - Kubernetes namespace

monitoring/
  prometheus/
    prometheus.yml - Scrape configuration
    alerts.yml     - Alert rules
  grafana/
    datasources/   - Prometheus data source
    dashboards/    - Custom dashboards

Dockerfile       - Multi-stage container build
docker-compose.yml - Local development stack
.github/workflows/ - CI/CD pipeline
```

## Key Features

### API
- Async request handling (Uvicorn)
- Automatic input validation (Pydantic schemas)
- OpenAPI/Swagger documentation auto-generated
- Comprehensive error handling
- Request logging and tracing
- CORS support for cross-origin requests

### Model
- Model loaded once at startup (no cold-start per request)
- Singleton pattern for thread safety
- Graceful shutdown on pod termination
- Top-K predictions with confidence scores
- Automatic image preprocessing (resize, normalize, format)

### Containerization
- Multi-stage build (builder stage discarded, reduces size)
- Non-root user execution (security best practice)
- Health checks configured in Dockerfile
- Layer caching optimization
- Image size ~1.5GB (includes PyTorch and model)

### Kubernetes
- 3 replicas by default (high availability)
- Rolling updates (zero-downtime deployments)
- Horizontal Pod Autoscaler (3-10 pods based on CPU)
- Liveness, readiness, and startup probes
- Resource requests and limits defined
- Pod anti-affinity (spread across nodes)
- Non-root security context
- Network policies (optional)

### Monitoring
- Prometheus scrapes metrics from `/metrics` endpoint
- Custom dashboards in Grafana for visualization
- Key metrics:
  - Request count per endpoint
  - Request latency (p50, p95, p99)
  - Error rate and types
  - Model confidence distribution
  - Pod resource usage (CPU, memory)
- Alert rules for anomalies

### Testing
- Unit tests for utilities and model
- Integration tests for API endpoints
- Fixtures for common test data
- Mocked external dependencies
- Edge case and error condition coverage
- 80%+ code coverage target

## Performance Targets

- **Latency**: p95 < 100ms (CPU inference)
- **Throughput**: 10+ concurrent requests per pod
- **Availability**: 99.9% uptime with 3 replicas
- **Scalability**: Auto-scales 3-10 pods based on load

## Configuration

All settings in `src/config.py`:

```python
MODEL_NAME = "resnet50"              # Model architecture
PRETRAINED = True                    # Use ImageNet weights
DEVICE = "cpu"                       # "cpu" or "cuda"
IMAGE_SIZE = (224, 224)             # Input dimensions
BATCH_SIZE = 1                      # Batch size per request
TOP_K = 5                           # Return top-K predictions
WORKERS = 4                         # Uvicorn workers
PORT = 8000                         # API port
LOG_LEVEL = "INFO"                  # Logging level
METRICS_PORT = 8000                 # Prometheus metrics port
```

## Deployment

### Local Development
```bash
make run-local
```

### Docker
```bash
make build-docker
docker run -p 8000:8000 model-serving:latest
```

### Kubernetes
```bash
make deploy-kubernetes
kubectl port-forward svc/model-api 8000:8000
```

### Testing
```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run specific test file
pytest tests/test_api.py -v
```

### Load Testing
```bash
make load-test
# Generates concurrent requests and shows latency stats
```

## Production Checklist

- [ ] Use GPU nodes for inference (update device in config)
- [ ] Enable HTTPS with valid certificates
- [ ] Add API authentication (API keys or OAuth2)
- [ ] Set up centralized logging (ELK stack or cloud service)
- [ ] Configure alerts in AlertManager
- [ ] Use private container registry
- [ ] Enable network policies for pod-to-pod communication
- [ ] Set up backup/restore procedures
- [ ] Run security scanning in CI/CD
- [ ] Enable pod security standards
- [ ] Configure resource quotas per namespace
- [ ] Document runbooks for common issues

## Design Decisions

**Why ResNet50?** - Uses well-known pretrained model for unambiguous testing. Focus is on infrastructure, not model novelty.

**Why FastAPI?** - Modern, fast, async-native framework with automatic Swagger docs. Production default for Python APIs.

**Why load model at startup?** - Avoids cold-start latency spikes. Model loading moved to deploy time where it's expected.

**Why multi-stage Dockerfile?** - Reduces image size and attack surface. Builder stage discarded in final image.

**Why plain YAML for Kubernetes?** - Keeps focus on Kubernetes concepts rather than templating. Helm is a separate exercise.

**Why Prometheus metrics?** - Industry-standard for metrics collection. Labels enable powerful querying (per-endpoint, per-pod, etc.).

**Why no authentication?** - Entry-level project. Auth framework added in later exercises.

## What's NOT Included (Intentionally)

- **Model batching** - Single-request inference. Batching in later exercises.
- **Model versioning** - One model per image. Registry integration later.
- **Canary/blue-green deploys** - Rolling updates only. Advanced strategies later.
- **Authentication** - Open endpoint for simplicity.
- **Distributed tracing** - Logging and metrics only.
- **Auto-scaling** - Static 3 replicas by default; HPA is optional.

## Troubleshooting

**Image classification is slow?**
- Check if running on CPU vs GPU (config.py DEVICE setting)
- Increase replica count or pod resources
- Check Prometheus for high error rates

**Kubernetes pods crashing?**
- Check logs: `kubectl logs -n model-serving <pod-name>`
- Verify resource limits vs actual usage
- Ensure model file exists and is accessible

**High error rate?**
- Check metrics in Grafana for error patterns
- Validate input image format (JPEG, PNG, WebP supported)
- Review API logs for exception details

**Load test not scaling?**
- Ensure HPA is active: `kubectl get hpa -n model-serving`
- Check CPU thresholds (default 70% in hpa.yaml)
- Verify node capacity for new pods

## Testing the API

```bash
# Health check
curl http://localhost:8000/health

# Get model info
curl http://localhost:8000/model/info

# Classify local image
curl -F "file=@/path/to/image.jpg" http://localhost:8000/predict/file

# Classify from URL
curl -X POST http://localhost:8000/predict/url \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com/image.jpg"}'

# View Swagger docs
open http://localhost:8000/docs
```

## Files Overview

| File | Purpose | Lines |
|------|---------|-------|
| `src/api.py` | FastAPI application and endpoints | 370 |
| `src/model.py` | ResNet50 model wrapper | 237 |
| `src/config.py` | Configuration management | 109 |
| `src/utils.py` | Image preprocessing utilities | 258 |
| `tests/test_api.py` | API integration tests | 289 |
| `tests/test_model.py` | Model inference tests | 219 |
| `tests/test_utils.py` | Utility function tests | 314 |
| `Dockerfile` | Container build definition | 52 |
| `docker-compose.yml` | Local development services | 68 |
| `kubernetes/deployment.yaml` | Pod deployment config | 118 |
| `kubernetes/hpa.yaml` | Auto-scaling rules | 44 |
| **Total** | Production-ready implementation | **2,125+** |

## Summary

This is a complete, working ML model serving system suitable for learning production infrastructure patterns. Every component works together: the API exposes the model, Docker packages it reliably, Kubernetes runs it at scale, and Prometheus+Grafana monitor it. The test suite ensures quality, and CI/CD automates the entire pipeline.

Use this as a reference architecture for any ML serving project.
