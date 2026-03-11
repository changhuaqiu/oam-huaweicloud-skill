# OAM Huawei Cloud Generator

A Claude Code skill that generates OAM (Open Application Model) compliant IaC code from existing Huawei Cloud resources. Enables portable application models that support multi-environment deployment (dev, test, prod).

## Overview

This skill transforms existing Huawei Cloud resources into standardized OAM applications that can be deployed across multiple environments using KubeVela or other OAM-compatible platforms.

## Why OAM?

OAM (Open Application Model) provides several key advantages for multi-environment deployment:

| Advantage | Description |
|-------------|-------------|
| **Separation of Concerns** | Developers define workloads, operators define traits |
| **Portability** | Same application model across different clouds/platforms |
| **Composability** | Mix and match capabilities through traits |
| **Standardization** | Consistent deployment practices across teams |
| **Environment Abstraction** | Single template for dev, test, prod |

## Features

- ✅ **Automatic Conversion** - Transform Huawei Cloud resources to OAM
- ✅ **Multi-Environment Support** - Dev, test, prod configurations
- ✅ **Resource Mapping** - Complete Huawei Cloud resource type support
- ✅ **Trait System** - Environment-specific operational capabilities
- ✅ **KubeVela Compatible** - Deploy with KubeVela platform
- ✅ **Validation** - Resource dependency and quota validation

## Installation

### Option 1: Clone Repository

```bash
git clone https://github.com/yourusername/oam-huaweicloud-skill.git ~/.claude/skills/oam-huaweicloud
```

### Option 2: Download Skill File

```bash
curl -o ~/.claude/skills/oam-huaweicloud.md \
  https://github.com/yourusername/oam-huaweicloud-skill/raw/main/SKILL.md
```

### Option 3: Add to Claude Code Marketplace

```bash
/plugin marketplace add yourusername/oam-huaweicloud-skill
/plugin install oam-huaweicloud
```

## Quick Start

### Prerequisites

1. **Huawei Cloud Resources** - Existing resources you want to model
2. **Terraform Configurations** (optional) - HCL files for your resources
3. **Python 3.8+** - For running generation scripts
4. **KubeVela Installation** (optional) - For deploying generated OAM

### Basic Usage

#### 1. Start Claude Code and Trigger the Skill

Simply describe what you need:

```
Generate an OAM application from my Huawei Cloud resources including ECS, RDS, and ELB
```

or

```
Convert my Terraform configuration to OAM for production deployment
```

#### 2. Provide Input Information

Claude will prompt for:

| Input | Example |
|--------|----------|
| Resource type | ECS, RDS, ELB |
| Environment | dev, test, prod |
| Source format | terraform, json, list |
| Source file | ./main.tf, resources.json |

#### 3. Receive Generated Files

The skill generates:

```
oam-app/
├── application.yaml         # Main application definition
├── components/
│   ├── web-server.yaml
│   ├── database.yaml
│   └── load-balancer.yaml
├── environments/
│   ├── dev-env.yaml
│   ├── test-env.yaml
│   └── prod-env.yaml
├── policies/
│   ├── resource-quota.yaml
│   └── security-policy.yaml
└── README.md
```

## Supported Huawei Cloud Resources

| Resource | Terraform Type | OAM Type |
|----------|----------------|-----------|
| Elastic Cloud Server | `huaweicloud_compute_instance` | `huaweicloud-ecs-instance` |
| Relational Database | `huaweicloud_rds_instance` | `huaweicloud-rds-instance` |
| Elastic Load Balance | `huaweicloud_lb_loadbalancer` | `huaweicloud-elb` |
| Virtual Private Cloud | `huaweicloud_vpc` | `huaweicloud-vpc` |
| VPC Subnet | `huaweicloud_vpc_subnet` | `huaweicloud-subnet` |
| Security Group | `huaweicloud_networking_secgroup` | `huaweicloud-security-group` |
| File Storage | `huaweicloud_sfs_file_system` | `huaweicloud-sfs` |

## Environment Configurations

### Development

```yaml
traits:
  - type: resource-labels
    properties:
      labels:
        env: dev
        cost-tracking: development
  - type: resource-quota
    properties:
      cpu: "2"
      memory: "4Gi"
```

### Test

```yaml
traits:
  - type: resource-labels
    properties:
      labels:
        env: test
        cost-tracking: testing
  - type: auto-scaling
    properties:
      minReplicas: 2
      maxReplicas: 4
```

### Production

```yaml
traits:
  - type: resource-labels
    properties:
      labels:
        env: prod
        cost-tracking: production
  - type: auto-scaling
    properties:
      minReplicas: 4
      maxReplicas: 10
  - type: backup-policy
    properties:
      enabled: true
      retentionDays: 30
```

## Deployment

### Using KubeVela

#### Deploy to Development

```bash
# Navigate to generated directory
cd oam-app

# Deploy to development environment
vela deploy -f application.yaml --env dev

# Check status
vela status --env dev
```

#### Deploy to Test

```bash
vela deploy -f application.yaml --env test
vela status --env test
```

#### Deploy to Production

```bash
# Validate first
vela validate -f application.yaml

# Dry run to check
vela dry-run -f application.yaml --env prod

# Deploy
vela deploy -f application.yaml --env prod

# Monitor deployment
vela status --env prod
vela logs --env prod --tail 100
```

### Manual Deployment

If not using KubeVela:

```bash
# Apply using kubectl
kubectl apply -f components/
kubectl apply -f environments/prod-env.yaml

# Check pods
kubectl get pods -n prod
```

## Advanced Usage

### Blue-Green Deployment

```bash
# Generate with blue-green configuration
vela apply -f application-blue-green.yaml

# Gradually shift traffic
vela patch route web-server --weight 50
vela patch route web-server --weight 100
```

### Canary Deployment

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: web-server-canary
spec:
  traits:
    - type: canary
      properties:
        replicas: 1
        weight: 10
```

### Rollback

```bash
# Save current state before deploy
vela status --env prod > backup-status.json

# If needed, rollback
vela rollback --env prod --to backup-status.json
```

## Using Generated Scripts

### Parse Terraform

```bash
python3 scripts/parse_terraform.py \
  --file main.tf \
  --output resources.json
```

### Generate OAM Components

```bash
python3 scripts/generate_oam_components.py \
  --resources resources.json \
  --environment prod \
  --app-name my-app \
  --output-dir ./oam-app
```

## Examples

### Example 1: Web Application with Database

**Input:**
```
Terraform configuration with:
- 2x ECS instances (web server)
- 1x RDS instance (MySQL)
- 1x ELB (application load balancer)
- 1x VPC with subnets
```

**Output:**
- OAM Application with 4 components
- Environment-specific traits for dev/test/prod
- Application scopes for each environment
- Complete deployment package

### Example 2: Microservices Architecture

**Input:**
```
5 microservices with:
- Each service on dedicated ECS instance
- Shared RDS cluster
- Shared ELB with routing rules
```

**Output:**
- OAM Application with service mesh traits
- Inter-service communication policies
- Environment-specific configurations
- Scaling policies per service

### Example 3: Legacy Migration

**Input:**
```
Current production deployment with:
- 10x ECS instances
- 3x RDS clusters
- 2x ELBs
- Complex networking
```

**Output:**
- Complete OAM model of current deployment
- Policy definitions for production standards
- Migration guide and validation scripts
- Comparison report (before/after)

## Best Practices

### Resource Naming

Use consistent naming:

```yaml
# Good
metadata:
  name: web-prod
  annotations:
    oam.dev/alias: "Web Server - Production"

# Avoid
metadata:
  name: webserverprod
  name: web-prod-cn-north-4-2024
```

### Environment Separation

1. **Use separate ApplicationScopes**
2. **Apply environment-specific resource quotas**
3. **Use distinct namespaces per environment**
4. **Implement network policies for isolation**

### Configuration Management

1. **Use config-inject trait for environment variables**
2. **Reference secrets from secret stores**
3. **Never hardcode environment-specific values**
4. **Validate configuration before deployment**

### Deployment Workflow

1. **Dev → Test → Prod**
2. **Automated testing between stages**
3. **Rollback plan for each deployment**
4. **Monitoring and alerts configured**
5. **Post-deployment verification**

## Troubleshooting

### Issue: Resource Quota Exceeded

```bash
# Check current quotas
vela get quota --env prod

# Request quota increase (via Huawei Cloud console)
# Update resource-quota trait
```

### Issue: Dependency Not Found

```bash
# Validate application before deploy
vela validate -f application.yaml

# Check resource exists
vela get {component-name} --env prod
```

### Issue: Environment Traits Conflict

```yaml
# Use environment-specific ApplicationScopes
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: prod-scope
spec:
  env:
    name: prod
    namespace: prod
```

## Skill Structure

```
oam-huaweicloud-skill/
├── SKILL.md                         # Main skill file
├── README.md                         # This file
├── scripts/
│   ├── parse_terraform.py             # Terraform parser
│   └── generate_oam_components.py     # OAM generator
└── references/
    ├── huaweicloud-resource-mapping.md  # Resource type mappings
    ├── multi-environment-best-practices.md  # Environment management
    └── kubvela-deployment-guide.md     # Deployment guide
```

## Contributing

Contributions welcome! Areas for improvement:

- Additional Huawei Cloud resource types
- More complex deployment patterns
- Enhanced validation rules
- Additional KubeVela integrations
- CI/CD pipeline examples

## References

- [OAM Specification](https://github.com/oam-dev/spec)
- [KubeVela Documentation](https://kubevela.io/)
- [Huawei Cloud Terraform Provider](https://registry.terraform.io/providers/huaweicloud/huaweicloud/latest/docs)
- [KubeVela Multi-Environment Tutorial](https://kubevela.io/docs/tutorials/multi-env/)

## License

MIT License - free to use and modify.

## Star History

If you find this skill helpful, please give it a star! ⭐

[![Star History Chart](https://api.star-history.com/svg?repos=yourusername/oam-huaweicloud-skill&type=Date)](https://star-history.com/#yourusername/oam-huaweicloud-skill&Date)
