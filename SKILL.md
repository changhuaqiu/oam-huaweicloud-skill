---
name: oam-huaweicloud
description: Generate OAM (Open Application Model) compliant IaC code from existing Huawei Cloud resources. This skill should be used when users want to create portable application models that support multi-environment deployment (dev, test, prod) across Huawei Cloud resources using OAM specification and KubeVela.
---

# OAM Huawei Cloud Resource Generator

## About This Skill

This skill transforms existing Huawei Cloud resources into Open Application Model (OAM) compliant IaC code. It enables portable application models that support multi-environment deployment (dev, test, prod) using OAM specification and can be deployed via KubeVela or other OAM-compatible platforms.

## When to Use This Skill

Use this skill when:
- User has existing Huawei Cloud resources (ECS, RDS, ELB, VPC, etc.)
- User wants to create portable application models
- User needs multi-environment deployment (dev/test/prod)
- User wants to use OAM specification for application delivery
- User wants to deploy via KubeVela or similar OAM platforms
- User needs to standardize infrastructure as code

## OAM Core Concepts

### Component (组件)

Deployable units in an application:

| Component Type | Description | Huawei Cloud Mapping |
|----------------|-------------|-------------------|
| Workload | Kubernetes workloads (Deployment, StatefulSet, Service) | CCE workloads |
| Cloud Resource | Cloud provider resources managed via Terraform | ECS, RDS, ELB, VPC, SFS |

### Trait (特征)

Operational capabilities applied to components:

| Trait | Description | Example Usage |
|--------|-------------|----------------|
| ResourceLabels | Add environment and organizational labels | `env: production`, `team: backend` |
| ResourceQuota | Limit resource consumption | CPU/memory limits |
| AutoScaling | Configure automatic scaling | Scale based on metrics |
| HealthCheck | Define health check endpoints | Probe HTTP/TCP endpoints |
| ConfigInject | Inject configuration | Environment variables, ConfigMaps |

### ApplicationScope (应用作用域)

Groups related components and traits:

```yaml
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: my-app-production
spec:
  components:
    - componentName: web-server
    - componentName: database
  policies:
    - name: production-policy
      type: resource-quota
```

### Policy (策略)

High-level application-level controls:

| Policy Type | Description |
|-------------|-------------|
| EnvironmentPolicy | Define environment-specific configurations |
| ResourceQuotaPolicy | Set resource limits per environment |
| SecurityPolicy | Define security rules across components |
| PlacementPolicy | Control resource placement across clouds/regions |

## Skill Workflow

### Step 1: Gather Input Information

Prompt the user for the following:

| Input | Type | Required | Description |
|--------|--------|-----------|-------------|
| `--resource-type` | string | Yes | Type of Huawei Cloud resource (ECS, RDS, ELB, VPC, CCE, etc.) |
| `--environment` | string | Yes | Target environment (dev, test, prod) |
| `--source-format` | string | No | Input format (terraform, json, list) |
| `--source-file` | string | No | Path to resource definition file |
| `--output-dir` | string | No | Output directory (default: `./oam-app`) |
| `--include-network` | bool | No | Include VPC/subnet/network components |
| `--template-mode` | bool | No | Generate reusable template with parameters |

### Step 2: Parse Input Resources

Based on input format:

**For Terraform format:**
1. Parse Terraform HCL files
2. Extract resource definitions (huaweicloud_*)
3. Identify resource dependencies
4. Map Terraform resources to OAM Components

**For JSON format:**
1. Parse JSON resource description
2. Validate required fields
3. Convert to internal model

**For list format:**
1. Read resource list (CSV/JSON)
2. Request additional details for each resource
3. Build resource models

### Step 3: Map Huawei Resources to OAM Components

Create mapping between Huawei Cloud resources and OAM Component definitions:

#### ECS (Elastic Cloud Server)

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: web-server
  labels:
    oam.dev/alias: "Web Server"
spec:
  type: huaweicloud-ecs-instance
  properties:
    instanceType: "s6.large.2"
    imageId: "ami-xxx"
    vpcId: "vpc-xxx"
    subnetId: "subnet-xxx"
    securityGroupIds:
      - "sg-xxx"
  traits:
    - type: resource-labels
      properties:
        labels:
          env: {{ENVIRONMENT}}
          workload: web
    - type: resource-quota
      properties:
        cpu: "4"
        memory: "8Gi"
```

#### RDS (Relational Database Service)

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: database
spec:
  type: huaweicloud-rds-instance
  properties:
    engine: "mysql"
    engineVersion: "8.0"
    instanceType: "rds.mysql.x1.large.2"
    vpcId: "vpc-xxx"
    subnetId: "subnet-xxx"
  traits:
    - type: resource-labels
      properties:
        labels:
          env: {{ENVIRONMENT}}
          workload: database
    - type: health-check
      properties:
        port: 3306
        protocol: TCP
```

#### ELB (Elastic Load Balance)

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: load-balancer
spec:
  type: huaweicloud-elb
  properties:
    type: "application"
    vpcId: "vpc-xxx"
    subnetId: "subnet-xxx"
    listeners:
      - protocol: HTTP
        port: 80
        backendPort: 8080
  traits:
    - type: health-check
      properties:
        path: "/health"
        interval: 30
        timeout: 5
```

### Step 4: Generate Environment-Specific Traits

Create traits for each target environment:

**Development Environment:**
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

**Test Environment:**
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
      targetCPUUtilization: 70
```

**Production Environment:**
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
      targetCPUUtilization: 60
  - type: backup-policy
    properties:
      enabled: true
      retentionDays: 30
```

### Step 5: Generate Application Definition

Create the main Application YAML:

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Application
metadata:
  name: my-app
spec:
  components:
    - name: web-server
      type: huaweicloud-ecs-instance
      properties: {{WEBSERVER_PROPERTIES}}
      traits: {{ENVIRONMENT_TRAITS}}
    - name: database
      type: huaweicloud-rds-instance
      properties: {{DATABASE_PROPERTIES}}
      traits: {{ENVIRONMENT_TRAITS}}
    - name: load-balancer
      type: huaweicloud-elb
      properties: {{ELB_PROPERTIES}}
      traits: {{ENVIRONMENT_TRAITS}}
  policies:
    - name: environment-{{ENVIRONMENT}}
      type: environment-policy
      properties:
        environment: {{ENVIRONMENT}}
        costCenter: "team-{{TEAM}}"
```

### Step 6: Generate Multi-Environment Configuration

Create environment-specific ApplicationScope definitions:

**dev-env.yaml:**
```yaml
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: dev-scope
spec:
  env:
    name: dev
    namespace: dev
  resourceQuota:
    cpu: "10"
    memory: "20Gi"
```

**test-env.yaml:**
```yaml
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: test-scope
spec:
  env:
    name: test
    namespace: test
  resourceQuota:
    cpu: "20"
    memory: "40Gi"
```

**prod-env.yaml:**
```yaml
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: prod-scope
spec:
  env:
    name: prod
    namespace: prod
  resourceQuota:
    cpu: "50"
    memory: "100Gi"
```

### Step 7: Output Files

Generate the following directory structure:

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

### Step 8: Generate Deployment Instructions

Create deployment guide:

**Deploy to Development:**
```bash
vela deploy -f application.yaml --env dev
```

**Deploy to Test:**
```bash
vela deploy -f application.yaml --env test
```

**Deploy to Production:**
```bash
vela deploy -f application.yaml --env prod
```

## Huawei Cloud Resource Types

Supported resource types and their OAM mappings:

| Huawei Cloud Resource | OAM Component Type | Required Properties |
|-------------------|-------------------|-------------------|
| `huaweicloud_compute_instance` | `huaweicloud-ecs-instance` | instanceType, imageId, vpcId, subnetId |
| `huaweicloud_rds_instance` | `huaweicloud-rds-instance` | engine, engineVersion, instanceType, vpcId |
| `huaweicloud_lb_loadbalancer` | `huaweicloud-elb` | type, vpcId, subnetId, listeners |
| `huaweicloud_vpc` | `huaweicloud-vpc` | cidr, region |
| `huaweicloud_vpc_subnet` | `huaweicloud-subnet` | vpcId, cidr |
| `huaweicloud_networking_secgroup` | `huaweicloud-security-group` | vpcId, rules |
| `huaweicloud_sfs_file_system` | `huaweicloud-sfs` | size, vpcId, availabilityZone |

## Common Use Cases

### Use Case 1: Web Application with Database

Transform existing web + database resources:

```
Convert my Terraform ECS and RDS resources to OAM for
multi-environment deployment with environment-specific
resource quotas and auto-scaling.
```

**Generated:**
- Web server component (ECS)
- Database component (RDS)
- Environment-specific traits (dev/test/prod)
- Application scopes for each environment

### Use Case 2: Microservices Architecture

Transform multiple microservice resources:

```
Convert my 5 microservices (each with ECS) and shared
RDS/ELB to OAM with service discovery
and inter-service communication traits.
```

**Generated:**
- 5 service components
- Shared infrastructure components
- Service mesh traits for communication
- Environment-specific configurations

### Use Case 3: Legacy Migration

Migrate existing Huawei Cloud deployment:

```
Take my current production deployment configuration
and create OAM model for consistent deployment
across new environments.
```

**Generated:**
- Complete application model
- Policy definitions for production standards
- Migration guide and validation scripts

## Troubleshooting

### Issue: Resource dependencies not resolved

**Solutions:**
- Verify Terraform resources have proper `depends_on` declarations
- Check that VPC/subnet IDs are consistent across components
- Ensure shared resources are defined before dependent components

### Issue: Environment traits conflict

**Solutions:**
- Use separate ApplicationScope for each environment
- Define environment-specific policies clearly
- Validate that trait properties don't overlap

### Issue: KubeVela deployment fails

**Solutions:**
- Verify OAM version compatibility with KubeVela
- Check that custom component types are registered
- Ensure all required CRDs are installed on cluster

## Bundled Resources

### Scripts (`scripts/`)

- `parse_terraform.py` - Parse Terraform HCL files
- `generate_oam_components.py` - Generate OAM Component YAML
- `generate_env_scopes.py` - Generate environment ApplicationScopes

### References (`references/`)

- `huaweicloud-resource-mapping.md` - Complete resource type mappings
- `oam-specification.md` - OAM specification reference
- `kubvela-deployment-guide.md` - KubeVela deployment instructions
- `multi-environment-best-practices.md` - Environment management best practices

## References

- [OAM Specification](https://github.com/oam-dev/spec)
- [KubeVela Documentation](https://kubevela.io/)
- [KubeVela Multi-Environment Deployment](https://kubevela.io/docs/tutorials/multi-env/)
- [Huawei Cloud Terraform Provider](https://registry.terraform.io/providers/huaweicloud/huaweicloud/latest/docs)
