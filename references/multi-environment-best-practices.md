# Multi-Environment Deployment Best Practices

## Overview

This guide covers best practices for deploying applications across multiple environments (dev, test, prod) using OAM (Open Application Model) and KubeVela.

## Environment Separation Strategies

### Strategy 1: Separate Namespaces

Use Kubernetes namespaces for logical separation:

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

**Pros:**
- Simple to implement
- Shared cluster resources
- Easy resource sharing between environments

**Cons:**
- Potential resource contention
- Security boundary is logical only
- Shared failure domain

### Strategy 2: Separate Clusters

Use dedicated clusters for each environment:

```yaml
# dev-cluster
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: dev-scope
spec:
  env:
    name: dev
    cluster: dev-cluster
    namespace: default

# prod-cluster
apiVersion: core.oam.dev/v1alpha2
kind: ApplicationScope
metadata:
  name: prod-scope
spec:
  env:
    name: prod
    cluster: prod-cluster
    namespace: default
```

**Pros:**
- Complete isolation
- Separate failure domains
- Different resource configurations
- Independent scaling

**Cons:**
- Higher operational overhead
- More infrastructure cost
- Duplicate monitoring setup

### Strategy 3: Hybrid Approach (Recommended)

Use shared clusters with strict resource quotas:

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
    persistentVolumeClaims: 50
  policies:
    - name: security-policy
      type: security
      properties:
        networkPolicy: "strict"
        podSecurityPolicy: "restricted"
```

**Pros:**
- Cost-effective
- Good isolation with resource quotas
- Easier management than multiple clusters
- Can scale horizontally

**Cons:**
- Requires careful quota management
- Still some shared infrastructure

## Environment Configuration

### Development Environment

**Characteristics:**
- Rapid iteration
- Frequent deployments
- Debugging enabled
- Lower resource requirements

**Configuration:**
```yaml
apiVersion: core.oam.dev/v1beta1
kind: Application
metadata:
  name: my-app-dev
  annotations:
    oam.dev/environment: dev
spec:
  components:
    - name: web-server
      traits:
        - type: resource-labels
          properties:
            labels:
              env: dev
        - type: debug-mode
          properties:
            enabled: true
            logLevel: debug
        - type: hot-reload
          properties:
            enabled: true
```

### Test Environment

**Characteristics:**
- Production-like configuration
- Load testing enabled
- Staging data
- Moderate resources

**Configuration:**
```yaml
apiVersion: core.oam.dev/v1beta1
kind: Application
metadata:
  name: my-app-test
  annotations:
    oam.dev/environment: test
spec:
  components:
    - name: web-server
      traits:
        - type: resource-labels
          properties:
            labels:
              env: test
        - type: resource-quota
          properties:
            cpu: "4"
            memory: "8Gi"
        - type: load-testing
          properties:
            enabled: true
```

### Production Environment

**Characteristics:**
- Maximum reliability
- High availability
- Comprehensive monitoring
- Optimized performance

**Configuration:**
```yaml
apiVersion: core.oam.dev/v1beta1
kind: Application
metadata:
  name: my-app-prod
  annotations:
    oam.dev/environment: prod
spec:
  components:
    - name: web-server
      traits:
        - type: resource-labels
          properties:
            labels:
              env: prod
        - type: auto-scaling
          properties:
            minReplicas: 4
            maxReplicas: 10
        - type: high-availability
          properties:
            enabled: true
            multiAz: true
        - type: backup-policy
          properties:
            enabled: true
            retentionDays: 30
  policies:
    - name: security-policy
      type: security
      properties:
        networkPolicy: strict
        auditLogging: true
```

## Deployment Workflow

### Pre-Deployment Checklist

| Check | Description |
|--------|-------------|
| Configuration validation | Verify all env-specific variables |
| Resource availability | Check quota in target environment |
| Dependency check | Ensure all dependencies exist |
| Backup verification | Verify recent backup availability (prod) |
| Monitoring setup | Ensure alerts configured |

### Deployment Steps

1. **Prepare**
   ```bash
   # Validate configuration
   vela validate -f application.yaml

   # Dry run
   vela dry-run -f application.yaml --env prod
   ```

2. **Deploy to Development**
   ```bash
   vela deploy -f application.yaml --env dev
   vela status --env dev
   ```

3. **Test in Development**
   - Run integration tests
   - Verify application functionality
   - Check logs for errors

4. **Deploy to Test**
   ```bash
   vela deploy -f application.yaml --env test
   vela status --env test
   ```

5. **Smoke Test**
   - Critical path validation
   - Load testing
   - Performance validation

6. **Deploy to Production**
   ```bash
   # Schedule maintenance window
   vela deploy -f application.yaml --env prod
   vela status --env prod
   ```

7. **Production Verification**
   - Health checks
   - Metrics monitoring
   - Log aggregation
   - Alert validation

### Rollback Strategy

Always have a rollback plan:

```bash
# Before deployment, save current state
vela status --env prod > prod-status-backup.json

# If deployment fails, rollback
vela rollback --env prod --to previous

# Or manually apply previous version
vela apply -f previous-application.yaml --env prod
```

## Configuration Management

### Environment Variables

Use environment-specific configuration:

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Component
metadata:
  name: web-server
spec:
  type: huaweicloud-ecs-instance
  traits:
    - type: config-inject
      properties:
        env:
          DATABASE_URL: "jdbc:mysql://dev-db:3306/myapp"
          CACHE_URL: "redis://dev-cache:6379"
          LOG_LEVEL: "DEBUG"
```

For production:

```yaml
traits:
  - type: config-inject
    properties:
      env:
        DATABASE_URL: "jdbc:mysql://prod-db:3309/myapp"
        CACHE_URL: "redis://prod-cache:6379"
        LOG_LEVEL: "INFO"
```

### Secret Management

Never hardcode sensitive values:

```yaml
# Use secret references
traits:
  - type: config-inject
    properties:
      secrets:
        - name: database-password
          ref: secret/database-password
        - name: api-key
          ref: secret/api-key
```

## Promotion Strategies

### Blue-Green Deployment

```yaml
apiVersion: core.oam.dev/v1beta1
kind: Application
metadata:
  name: my-app-blue-green
spec:
  components:
    - name: web-server-blue
      traits:
        - type: route
          properties:
            weight: 100
    - name: web-server-green
      traits:
        - type: route
          properties:
            weight: 0
```

Gradually shift traffic:

```bash
# Deploy new version to green
vela apply -f app-green.yaml

# Shift 50% traffic
vela patch route web-server-blue --weight 50
vela patch route web-server-green --weight 50

# Shift 100% to new version
vela patch route web-server-blue --weight 0
vela patch route web-server-green --weight 100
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
        weight: 10  # 10% traffic
        metrics:
          - name: error-rate
            threshold: 1
          - name: response-time
            threshold: 500
```

## Monitoring and Observability

### Per-Environment Monitoring

Configure different monitoring levels:

```yaml
# Development - basic monitoring
traits:
  - type: monitoring
    properties:
      level: basic
      logCollection: all
      metrics: cpu,memory

# Test - comprehensive monitoring
traits:
  - type: monitoring
    properties:
      level: comprehensive
      logCollection: all
      metrics: cpu,memory,requests,errors
      alerts:
        - type: error-rate
          threshold: 5

# Production - full observability
traits:
  - type: monitoring
    properties:
      level: full
      logCollection: all
      metrics: cpu,memory,requests,errors,latency
      alerts:
        - type: error-rate
          threshold: 1
        - type: response-time
          threshold: 300
        - type: pod-restart
          threshold: 3
      tracing: enabled
      distributed-tracing: enabled
```

## Cost Management

### Resource Right-Sizing

Monitor and adjust based on usage:

```yaml
# Use auto-scaling for variable workloads
traits:
  - type: auto-scaling
    properties:
      minReplicas: 2
      maxReplicas: 10
      targetCPUUtilization: 60
      scaleDownCooldown: 300
      scaleUpCooldown: 60
```

### Environment-Based Quotas

Set appropriate limits per environment:

```yaml
# Development - lower quotas
resourceQuota:
  cpu: "10"
  memory: "20Gi"
  persistentVolumeClaims: 10

# Production - higher quotas
resourceQuota:
  cpu: "100"
  memory: "200Gi"
  persistentVolumeClaims: 100
```

## Security Considerations

### Network Segmentation

- Use different VPCs for production vs non-production
- Apply network policies per environment
- Use private endpoints for databases
- Limit external access to production

### Access Control

- Use separate IAM roles per environment
- Implement least privilege access
- Rotate credentials regularly
- Audit access logs

### Secrets Management

- Never commit secrets to Git
- Use secret management systems
- Rotate secrets regularly
- Use environment-specific secrets

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|--------|---------|----------|
| Deployment fails in prod | Resource quota exceeded | Check quotas, request increase |
| Database connection fails | Wrong endpoint | Verify config-inject trait values |
| Scaling not working | Metrics not configured | Enable monitoring trait |
| Rollback fails | No backup state | Always save state before deploy |

### Debug Commands

```bash
# Check application status
vela status --env {env}

# View logs
vela logs {component-name} --env {env}

# Get detailed information
vela get {component-name} --env {env} -o yaml

# Validate configuration
vela validate -f application.yaml
```
