# Huawei Cloud Resource to OAM Mapping Reference

## Overview

This document provides detailed mappings between Huawei Cloud resources and OAM (Open Application Model) component types, including required properties, configuration examples, and best practices.

## Resource Type Mappings

### 1. ECS (Elastic Cloud Server)

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_compute_instance` | `huaweicloud-ecs-instance` | Cloud virtual machine instance |

**Required Properties:**
```yaml
properties:
  instanceType: string      # e.g., "s6.large.2"
  imageId: string          # Image ID to use
  vpcId: string           # VPC ID
  subnetId: string         # Subnet ID
```

**Optional Properties:**
```yaml
properties:
  securityGroupIds: [string]  # List of security group IDs
  availabilityZone: string     # Availability zone
  rootVolume: {
    type: string           # Volume type (SAS, SSD)
    size: number          # Size in GB
  }
  dataVolumes: [{
    type: string
    size: number
  }]
```

**OAM Component Example:**
```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: web-server
spec:
  type: huaweicloud-ecs-instance
  properties:
    instanceType: "s6.large.2"
    imageId: "ami-12345678"
    vpcId: "vpc-xxx"
    subnetId: "subnet-xxx"
    securityGroupIds:
      - "sg-xxx"
```

### 2. RDS (Relational Database Service)

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_rds_instance` | `huaweicloud-rds-instance` | Managed relational database |

**Required Properties:**
```yaml
properties:
  engine: string           # mysql, postgresql, sqlserver
  engineVersion: string     # Engine version, e.g., "8.0"
  instanceType: string     # e.g., "rds.mysql.x1.large.2"
  vpcId: string
  subnetId: string
```

**Optional Properties:**
```yaml
properties:
  port: number            # Database port
  backupStrategy: {
    start_time: string    # Backup start time
    keep_days: number     # Backup retention days
  }
  ha: {
    enabled: boolean       # High availability
    replication_mode: string  # async, semisync
  }
```

### 3. ELB (Elastic Load Balance)

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_lb_loadbalancer` | `huaweicloud-elb` | Application load balancer |

**Required Properties:**
```yaml
properties:
  type: string           # "application" or "network"
  vpcId: string
  subnetId: string
```

**Optional Properties:**
```yaml
properties:
  listeners: [{
    protocol: string       # TCP, UDP, HTTP, HTTPS
    port: number
    backendPort: number
    backendProtocol: string
    certificateId: string   # For HTTPS
  }]
  healthCheck: {
    protocol: string      # TCP, UDP, HTTP, HTTPS
    port: number
    path: string          # For HTTP/HTTPS
    interval: number       # Check interval in seconds
    timeout: number       # Timeout in seconds
    healthyThreshold: number
    unhealthyThreshold: number
  }
```

### 4. VPC (Virtual Private Cloud)

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_vpc` | `huaweicloud-vpc` | Virtual private network |

**Required Properties:**
```yaml
properties:
  cidr: string            # CIDR block, e.g., "192.168.0.0/16"
```

**Optional Properties:**
```yaml
properties:
  name: string
  description: string
```

### 5. Subnet

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_vpc_subnet` | `huaweicloud-subnet` | VPC subnet |

**Required Properties:**
```yaml
properties:
  vpcId: string
  cidr: string            # Subnet CIDR, e.g., "192.168.1.0/24"
```

**Optional Properties:**
```yaml
properties:
  gatewayIp: string
  name: string
  availabilityZone: string
```

### 6. Security Group

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_networking_secgroup` | `huaweicloud-security-group` | Network security group |

**Required Properties:**
```yaml
properties:
  vpcId: string
```

**Optional Properties:**
```yaml
properties:
  name: string
  description: string
  rules: [{
    direction: string      # "ingress" or "egress"
    protocol: string       # TCP, UDP, ICMP, GRE, or any
    portRangeMin: number
    portRangeMax: number
    remoteIpPrefix: string
    remoteGroupId: string
    action: string        # "allow" or "deny"
  }]
```

### 7. SFS (Scalable File Service)

| Terraform Type | OAM Type | Description |
|----------------|-----------|-------------|
| `huaweicloud_sfs_file_system` | `huaweicloud-sfs` | File storage service |

**Required Properties:**
```yaml
properties:
  size: number            # Capacity in GB
  vpcId: string
  availabilityZone: string
```

**Optional Properties:**
```yaml
properties:
  shareProto: string      # NFS, CIFS
  name: string
  description: string
```

## Common OAM Traits for Huawei Cloud

### ResourceLabels Trait

Apply environment and organizational labels:

```yaml
traits:
  - type: resource-labels
    properties:
      labels:
        env: prod
        team: backend
        workload: web
        region: cn-north-4
```

### ResourceQuota Trait

Limit resource consumption:

```yaml
traits:
  - type: resource-quota
    properties:
      cpu: "4"
      memory: "8Gi"
      disk: "100Gi"
```

### AutoScaling Trait

Configure automatic scaling:

```yaml
traits:
  - type: auto-scaling
    properties:
      minReplicas: 2
      maxReplicas: 10
      targetCPUUtilization: 60
      scaleUpCooldown: 300
      scaleDownCooldown: 300
```

### HealthCheck Trait

Define health check configuration:

```yaml
traits:
  - type: health-check
    properties:
      protocol: HTTP
      port: 8080
      path: "/health"
      interval: 30
      timeout: 5
      healthyThreshold: 3
      unhealthyThreshold: 2
```

### BackupPolicy Trait

Configure backup strategy:

```yaml
traits:
  - type: backup-policy
    properties:
      enabled: true
      retentionDays: 30
      backupTime: "02:00"
```

## Environment-Specific Configurations

### Development Environment

**Resource Labels:**
- `env: dev`
- `cost-tracking: development`
- `monitoring: basic`

**Resource Quotas:**
- CPU: Lower limit (2-4 cores)
- Memory: Lower limit (4-8Gi)
- Storage: Lower limit

**Scaling:**
- No auto-scaling (manual)
- Minimal redundancy

### Test Environment

**Resource Labels:**
- `env: test`
- `cost-tracking: testing`
- `monitoring: standard`

**Resource Quotas:**
- CPU: Medium limit (4-8 cores)
- Memory: Medium limit (8-16Gi)
- Storage: Medium limit

**Scaling:**
- Limited auto-scaling (2-4 replicas)
- Moderate redundancy

### Production Environment

**Resource Labels:**
- `env: prod`
- `cost-tracking: production`
- `monitoring: comprehensive`
- `sla: standard`

**Resource Quotas:**
- CPU: Higher limit (8-16+ cores)
- Memory: Higher limit (16-32+Gi)
- Storage: Higher limit

**Scaling:**
- Full auto-scaling (4-10+ replicas)
- High availability (multi-AZ)
- Backup enabled

## Best Practices

### 1. Naming Conventions

Use consistent naming across environments:

| Pattern | Example |
|----------|-----------|
| `{service}-{env}` | `web-prod`, `db-prod` |
| `{env}-{service}` | `prod-web`, `prod-db` |
| `{service}-{env}-{region}` | `web-prod-cn-north-4` |

### 2. Resource Tagging

Apply standardized tags:

```yaml
labels:
  # Required
  env: {dev|test|prod}
  workload: {web|database|cache}
  team: {backend|frontend|platform}

  # Recommended
  region: {cn-north-4|ap-southeast-1}
  cost-center: {team-id}
  owner: {user-id}
  created-by: {oam-generator}
```

### 3. Dependency Management

Define resource dependencies clearly:

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: database
spec:
  type: huaweicloud-rds-instance
  properties:
    vpcId: "vpc-xxx"
    subnetId: "subnet-db-xxx"  # Dedicated subnet
  traits:
    - type: depends-on
      properties:
        resources:
          - name: network-vpc
          - name: security-group
```

### 4. Security Considerations

- Use security groups instead of open ports
- Apply least privilege principle
- Separate production and test networks
- Use private subnets for databases
- Enable VPC endpoint for SFS access

### 5. Cost Optimization

- Use shared resources where appropriate
- Implement right-sizing based on metrics
- Use reserved instances for stable workloads
- Enable auto-scaling for variable workloads
- Monitor and optimize storage regularly
