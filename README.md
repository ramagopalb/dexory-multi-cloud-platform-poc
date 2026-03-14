# Dexory Multi-Cloud Platform POC

**Proof of Concept for Senior Infrastructure Engineer role at Dexory**

This POC demonstrates multi-cloud Kubernetes platform engineering with Terraform, GitHub Actions CI/CD, Go-based automation tooling, and Grafana observability—all key requirements for Dexory's rapidly expanding infrastructure.

## Overview

A production-ready multi-cloud infrastructure framework that supports:
- **Multi-cloud Kubernetes**: Platform modules for AWS EKS, Azure AKS, and GCP GKE
- **Terraform Cloud integration**: Repeatable environment provisioning with drift detection
- **GitHub Actions CI/CD**: Reusable workflow templates for multiple engineering teams
- **Go automation tooling**: Custom infrastructure management and self-service workflows
- **Grafana observability**: Unified monitoring, logging, and alerting across cloud providers

## Architecture

```
dexory-multi-cloud-platform-poc/
├── terraform/                    # Multi-cloud IaC modules
│   ├── modules/
│   │   ├── aws-eks/             # AWS EKS cluster + VPC + IAM
│   │   ├── azure-aks/           # Azure AKS cluster + VNet + RBAC
│   │   ├── gcp-gke/             # GCP GKE cluster + VPC + IAM
│   │   └── observability/       # Grafana/Prometheus/Loki stack
│   └── environments/
│       ├── dev/                 # Development environment config
│       ├── staging/             # Staging environment config
│       └── prod/                # Production environment config
├── github-actions/              # CI/CD workflow templates
│   ├── workflows/
│   │   ├── deploy-app.yml       # Application deployment pipeline
│   │   ├── infra-plan.yml       # Terraform plan workflow
│   │   └── infra-apply.yml      # Terraform apply workflow
│   └── actions/                 # Custom composite actions
├── go-tooling/                  # Go-based automation tools
│   ├── cmd/
│   │   ├── cluster-provisioner/ # Cluster provisioning CLI
│   │   ├── cost-analyzer/       # Multi-cloud cost tracking
│   │   └── drift-detector/      # Terraform drift detection
│   └── pkg/                     # Shared Go packages
├── kubernetes/                  # K8s base manifests
│   ├── base/                    # Kustomize base configs
│   └── overlays/                # Environment-specific overlays
├── monitoring/                  # Observability configuration
│   ├── grafana/                 # Dashboards and datasources
│   ├── prometheus/              # Scrape configs and rules
│   └── loki/                    # Log aggregation config
└── tests/                       # Automated tests
    ├── terraform/               # Terraform module tests
    ├── integration/             # End-to-end integration tests
    └── go/                      # Go tooling unit tests
```

## Features

### 1. Multi-Cloud Kubernetes Modules
- **AWS EKS**: Managed Kubernetes with AWS VPC CNI, IAM OIDC, and EBS CSI
- **Azure AKS**: Managed Kubernetes with Azure CNI, Azure AD integration, and managed identities
- **GCP GKE**: Managed Kubernetes with GKE Autopilot, Workload Identity, and GCS CSI

### 2. Terraform Cloud Integration
- Remote state management with Terraform Cloud workspaces
- Automated drift detection and remediation workflows
- Policy-as-code enforcement (Sentinel/OPA integration ready)

### 3. GitHub Actions CI/CD Templates
- Reusable workflow templates for application deployment
- Multi-stage pipelines with security scanning gates
- Environment-specific deployment controls with approval gates
- Developer tooling for self-service deployments

### 4. Go Automation Tooling
- **cluster-provisioner**: CLI for self-service Kubernetes cluster creation
- **cost-analyzer**: Multi-cloud cost aggregation and reporting
- **drift-detector**: Real-time Terraform state drift detection

### 5. Grafana Observability Stack
- Unified dashboards for AWS, Azure, and GCP metrics
- Prometheus metrics collection across all clusters
- Loki log aggregation with multi-cloud forwarding

## Key Requirements Alignment (Dexory Role)

| Requirement | Implementation |
|-------------|----------------|
| 7+ years DevOps/Infrastructure | Demonstrated through enterprise-grade architecture |
| Multi-cloud (AWS/Azure/GCP) | All three clouds supported with Terraform modules |
| Terraform + Terraform Cloud | Full Terraform Cloud integration with remote state |
| Docker + Kubernetes | K8s modules for EKS/AKS/GKE with Kustomize overlays |
| GitHub Actions CI/CD | Reusable workflow templates for multiple teams |
| Go programming | Custom Go CLI tools for infrastructure automation |
| Grafana observability | Complete Grafana/Prometheus/Loki stack |
| High-growth startup experience | Designed for rapid scaling and multi-team support |

## Technical Highlights

### Terraform Module Design
```hcl
module "eks_cluster" {
  source = "./modules/aws-eks"

  cluster_name    = "dexory-prod"
  cluster_version = "1.28"
  vpc_cidr        = "10.0.0.0/16"

  node_groups = {
    general = {
      desired_size = 3
      min_size     = 2
      max_size     = 10
      instance_types = ["t3.large"]
    }
  }

  enable_cluster_autoscaler = true
  enable_metrics_server     = true
  enable_aws_load_balancer_controller = true
}
```

### GitHub Actions Workflow Template
```yaml
name: Deploy Application
on:
  workflow_call:
    inputs:
      environment:
        required: true
        type: string
      cloud_provider:
        required: true
        type: choice
        options: [aws, azure, gcp]

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: ${{ inputs.environment }}
    steps:
      - uses: actions/checkout@v4
      - name: Configure kubectl
        uses: ./.github/actions/configure-k8s
        with:
          cloud: ${{ inputs.cloud_provider }}
      - name: Deploy with Kustomize
        run: kubectl apply -k kubernetes/overlays/${{ inputs.environment }}
```

### Go Automation Tool Example
```go
// cluster-provisioner: Self-service Kubernetes cluster creation
package main

import (
    "github.com/ramagopalb/dexory-platform/pkg/terraform"
    "github.com/ramagopalb/dexory-platform/pkg/cloud"
)

func main() {
    provisioner := terraform.NewProvisioner(
        terraform.WithCloudProvider("aws"),
        terraform.WithClusterName("team-alpha"),
        terraform.WithNodeCount(3),
    )

    cluster, err := provisioner.CreateCluster()
    if err != nil {
        log.Fatal(err)
    }

    log.Printf("Cluster %s created successfully", cluster.Name)
}
```

## Testing

### Terraform Module Tests
```bash
# Run Terraform validation and formatting checks
cd terraform && terraform fmt -check -recursive
cd terraform && terraform validate

# Run terratest integration tests
cd tests/terraform && go test -v -timeout 30m
```

### Go Tooling Tests
```bash
# Run Go unit tests with coverage
cd go-tooling && go test ./... -coverprofile=coverage.out
cd go-tooling && go tool cover -html=coverage.out
```

### Integration Tests
```bash
# Run end-to-end integration tests
cd tests/integration && pytest -v test_multi_cloud.py
```

## Quick Start

### Prerequisites
- Terraform >= 1.6
- Go >= 1.21
- kubectl >= 1.28
- Cloud provider CLIs: aws-cli, az-cli, gcloud

### Deploy Development Environment

```bash
# Clone the repository
git clone https://github.com/ramagopalb/dexory-multi-cloud-platform-poc.git
cd dexory-multi-cloud-platform-poc

# Initialize Terraform
cd terraform/environments/dev
terraform init

# Plan infrastructure changes
terraform plan -out=tfplan

# Apply infrastructure
terraform apply tfplan

# Deploy observability stack
kubectl apply -k monitoring/grafana/
kubectl apply -k monitoring/prometheus/
kubectl apply -k monitoring/loki/
```

### Use Go Automation Tools

```bash
# Build Go tooling
cd go-tooling
go build -o bin/ ./cmd/...

# Create a new cluster
./bin/cluster-provisioner create \
  --cloud aws \
  --name team-beta \
  --nodes 3

# Analyze multi-cloud costs
./bin/cost-analyzer report --month 2026-03

# Detect Terraform drift
./bin/drift-detector scan --all-workspaces
```

## CI/CD Integration

The GitHub Actions workflows automatically:
1. Validate Terraform configurations on every PR
2. Run security scanning (tfsec, checkov) on infrastructure code
3. Execute terratest integration tests in isolated environments
4. Deploy to dev → staging → prod with approval gates
5. Monitor deployment health and auto-rollback on failure

## Observability

Access Grafana dashboards:
```bash
kubectl port-forward -n monitoring svc/grafana 3000:80
```

Pre-configured dashboards:
- **Multi-Cloud Overview**: Resource utilization across AWS/Azure/GCP
- **Kubernetes Health**: Cluster metrics, pod health, and resource quotas
- **Cost Tracking**: Real-time spend analysis by cloud provider
- **Application Performance**: Request rates, latency, and error rates

## Production Readiness

This POC demonstrates production-ready patterns including:
- ✅ Infrastructure-as-code with Terraform modules
- ✅ Multi-cloud support (AWS, Azure, GCP)
- ✅ Terraform Cloud integration for state management
- ✅ GitHub Actions CI/CD pipelines with security gates
- ✅ Go-based automation tooling for self-service workflows
- ✅ Unified observability via Grafana/Prometheus/Loki
- ✅ Automated testing (Terraform, Go, integration)
- ✅ Environment isolation (dev, staging, prod)
- ✅ Cost tracking and drift detection

## About This POC

**Author**: Ram Gopal Reddy Basireddy
**Role**: Senior Infrastructure Engineer
**Company**: Dexory
**Contact**: Rambasir142@gmail.com
**LinkedIn**: [linkedin.com/in/ram-ba-29b110261](https://www.linkedin.com/in/ram-ba-29b110261/)

This POC demonstrates the technical capabilities required for Dexory's Senior Infrastructure Engineer role, including multi-cloud platform engineering, Terraform expertise, Kubernetes orchestration, GitHub Actions automation, Go programming, and Grafana observability—all aligned with Dexory's rapid expansion and multi-team support requirements.
