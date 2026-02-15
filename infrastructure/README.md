# Infrastructure Deployment

This directory contains Infrastructure as Code (IaC) for deploying Travel Readiness Sentinel.

## Structure

```
infrastructure/
├── kubernetes/          # Kubernetes manifests
│   ├── base/            # Base configurations
│   │   ├── api-deployment.yaml
│   │   ├── mcp-deployment.yaml
│   │   ├── configmap.yaml
│   │   └── ingress.yaml
│   └── overlays/        # Environment-specific overrides
│       ├── dev/         # Development (1 replica, Ollama)
│       └── prod/        # Production (3 replicas, Azure OpenAI)
│
├── terraform/           # Cloud infrastructure provisioning
│   ├── modules/         # Reusable Terraform modules
│   │   └── aks-cluster/ # Azure AKS cluster module
│   └── environments/    # Environment-specific configs
│       ├── dev/         # Dev environment (1 node)
│       └── prod/        # Prod environment (3 nodes + ACR + OpenAI)
│
└── docker/              # Local development
    └── docker-compose.yml
```

## Quick Start

### Local Development (Docker Compose)
```bash
cd infrastructure/docker
docker-compose up
```

### Kubernetes (Dev)
```bash
# Apply dev environment
kubectl apply -k infrastructure/kubernetes/overlays/dev

# Check deployments
kubectl get pods -n travel-sentinel-dev
```

### Kubernetes (Prod)
```bash
# Apply production environment
kubectl apply -k infrastructure/kubernetes/overlays/prod

# Check deployments
kubectl get pods -n travel-sentinel-prod
```

### Terraform (Provision Cloud Infrastructure)
```bash
# Development
cd infrastructure/terraform/environments/dev
terraform init
terraform plan
terraform apply

# Production
cd infrastructure/terraform/environments/prod
terraform init
terraform plan
terraform apply
```

## Technologies

- **Kubernetes**: Container orchestration
- **Kustomize**: Configuration management
- **Terraform**: Cloud infrastructure provisioning
- **Docker Compose**: Local development
- **Azure AKS**: Managed Kubernetes service
- **Azure OpenAI**: Production LLM backend

## See Also

- **Detailed deployment guide**: `.local/reference/architecture/05-deployment-detailed.md`
