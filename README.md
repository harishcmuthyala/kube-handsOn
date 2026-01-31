# Learn Kubernetes & Docker by Deploying a Real Application

This tutorial will teach you Kubernetes and Docker by deploying a complete web application stack with a Redis cache.

## What You'll Learn

- How to containerize applications with Docker
- How to write Dockerfiles
- Kubernetes core concepts (Pods, Deployments, Services)
- How to deploy multi-container applications
- Basic kubectl commands

## Prerequisites

- Docker Desktop installed (includes Kubernetes)
- kubectl command-line tool
- A text editor

## Project Overview

We'll deploy a simple visitor counter web app that uses Redis to store the count. This demonstrates:
- Frontend container (Python Flask app)
- Backend container (Redis database)
- Container networking
- Service discovery

---

## Part 1: Understanding Docker

### What is Docker?

Docker packages applications and their dependencies into **containers** - lightweight, portable units that run consistently anywhere.

**Key Concepts:**
- **Image**: A blueprint for a container (like a class in programming)
- **Container**: A running instance of an image (like an object)
- **Dockerfile**: Instructions to build an image

### Step 1: Create the Application

First, let's create a simple Flask web application.

**File: `app.py`**
```python
from flask import Flask
import redis
import os

app = Flask(__name__)
redis_host = os.getenv('REDIS_HOST', 'localhost')
cache = redis.Redis(host=redis_host, port=6379)

@app.route('/')
def hello():
    count = cache.incr('hits')
    return f'''
    <html>
        <body style="font-family: Arial; text-align: center; padding: 50px;">
            <h1>Hello from Kubernetes!</h1>
            <p>This page has been visited <strong>{count}</strong> times.</p>
            <p>Hostname: {os.getenv('HOSTNAME', 'unknown')}</p>
        </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

**File: `requirements.txt`**
```
flask==3.0.0
redis==5.0.1
```

### Step 2: Create a Dockerfile

A Dockerfile defines how to build your container image.

**File: `Dockerfile`**
```dockerfile
# Start from a Python base image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Expose port 5000
EXPOSE 5000

# Command to run when container starts
CMD ["python", "app.py"]
```

**Understanding the Dockerfile:**
- `FROM`: Base image to start from
- `WORKDIR`: Sets the working directory
- `COPY`: Copies files from host to container
- `RUN`: Executes commands during build
- `EXPOSE`: Documents which port the app uses
- `CMD`: Default command when container runs

### Step 3: Build the Docker Image

```bash
# Build the image and tag it as "visitor-app"
docker build -t visitor-app:v1 .

# View your images
docker images
```

### Step 4: Test Locally with Docker

```bash
# Start Redis container
docker run -d --name redis-container redis:7-alpine

# Start your app container (linked to Redis)
docker run -d --name app-container \
  -e REDIS_HOST=redis-container \
  -p 5000:5000 \
  --link redis-container \
  visitor-app:v1

# Visit http://localhost:5000 in your browser

# View logs
docker logs app-container

# Stop and remove containers
docker stop app-container redis-container
docker rm app-container redis-container
```

---

## Part 2: Understanding Kubernetes

### What is Kubernetes?

Kubernetes (K8s) is a container orchestration platform that manages containerized applications across multiple machines.

**Key Concepts:**

- **Pod**: Smallest deployable unit, contains one or more containers
- **Deployment**: Manages a set of identical Pods (handles scaling, updates)
- **Service**: Provides stable networking to access Pods
- **Namespace**: Virtual cluster for organizing resources

### Architecture Overview

```
┌─────────────────────────────────────┐
│     Kubernetes Cluster              │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Deployment (manages Pods)   │  │
│  │  ┌────────┐    ┌────────┐   │  │
│  │  │  Pod   │    │  Pod   │   │  │
│  │  │┌──────┐│    │┌──────┐│   │  │
│  │  ││ App  ││    ││ App  ││   │  │
│  │  │└──────┘│    │└──────┘│   │  │
│  │  └────────┘    └────────┘   │  │
│  └──────────────────────────────┘  │
│           ▲                         │
│           │                         │
│  ┌────────┴─────────┐               │
│  │    Service       │               │
│  │  (load balancer) │               │
│  └──────────────────┘               │
└─────────────────────────────────────┘
```

### Step 5: Enable Kubernetes in Docker Desktop

1. Open Docker Desktop
2. Go to Settings → Kubernetes
3. Check "Enable Kubernetes"
4. Click "Apply & Restart"

Verify it's running:
```bash
kubectl cluster-info
kubectl get nodes
```

### Step 6: Deploy Redis to Kubernetes

Create a Deployment for Redis:

**File: `redis-deployment.yaml`**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis-deployment
spec:
  replicas: 1  # Number of Redis pods
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
```

**Understanding the YAML:**
- `apiVersion`: K8s API version
- `kind`: Type of resource (Deployment)
- `metadata`: Name and labels
- `spec.replicas`: How many copies to run
- `selector`: How to find Pods to manage
- `template`: Pod specification

Deploy it:
```bash
kubectl apply -f redis-deployment.yaml

# Check deployment status
kubectl get deployments
kubectl get pods
```

### Step 7: Create Redis Service

Services provide stable network endpoints for Pods.

**File: `redis-service.yaml`**
```yaml
apiVersion: v1
kind: Service
metadata:
  name: redis-service
spec:
  selector:
    app: redis  # Connects to Pods with this label
  ports:
  - port: 6379
    targetPort: 6379
  type: ClusterIP  # Internal-only service
```

Deploy it:
```bash
kubectl apply -f redis-service.yaml

# View services
kubectl get services
```

Now other Pods can reach Redis at `redis-service:6379`!

### Step 8: Deploy the Web Application

**File: `app-deployment.yaml`**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: visitor-app-deployment
spec:
  replicas: 3  # Run 3 copies for high availability
  selector:
    matchLabels:
      app: visitor-app
  template:
    metadata:
      labels:
        app: visitor-app
    spec:
      containers:
      - name: visitor-app
        image: visitor-app:v1
        imagePullPolicy: Never  # Use local image
        ports:
        - containerPort: 5000
        env:
        - name: REDIS_HOST
          value: "redis-service"  # DNS name of the service
```

Deploy it:
```bash
kubectl apply -f app-deployment.yaml

# Watch pods come online
kubectl get pods -w
```

### Step 9: Expose the Application

**File: `app-service.yaml`**
```yaml
apiVersion: v1
kind: Service
metadata:
  name: visitor-app-service
spec:
  selector:
    app: visitor-app
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer  # Exposes externally
```

Deploy it:
```bash
kubectl apply -f app-service.yaml

# Get the external URL
kubectl get services visitor-app-service
```

Visit `http://localhost` in your browser!

---

## Part 3: Essential kubectl Commands

### Viewing Resources

```bash
# List all resources
kubectl get all

# List pods with more details
kubectl get pods -o wide

# Describe a specific pod (detailed info)
kubectl describe pod <pod-name>

# View pod logs
kubectl logs <pod-name>

# Follow logs in real-time
kubectl logs -f <pod-name>

# Get logs from all pods with a label
kubectl logs -l app=visitor-app
```

### Interacting with Pods

```bash
# Execute command in a pod
kubectl exec <pod-name> -- ls /app

# Get interactive shell
kubectl exec -it <pod-name> -- /bin/sh

# Port forward to a pod (for debugging)
kubectl port-forward <pod-name> 8080:5000
```

### Scaling

```bash
# Scale deployment to 5 replicas
kubectl scale deployment visitor-app-deployment --replicas=5

# Watch pods scale up
kubectl get pods -w

# Scale back down
kubectl scale deployment visitor-app-deployment --replicas=2
```

### Updating Applications

```bash
# Update the image version
kubectl set image deployment/visitor-app-deployment \
  visitor-app=visitor-app:v2

# Check rollout status
kubectl rollout status deployment/visitor-app-deployment

# View rollout history
kubectl rollout history deployment/visitor-app-deployment

# Rollback to previous version
kubectl rollout undo deployment/visitor-app-deployment
```

### Troubleshooting

```bash
# Check events (useful for debugging)
kubectl get events --sort-by='.lastTimestamp'

# Describe deployment to see issues
kubectl describe deployment visitor-app-deployment

# Check resource usage
kubectl top pods
kubectl top nodes
```

### Cleanup

```bash
# Delete specific resources
kubectl delete service visitor-app-service
kubectl delete deployment visitor-app-deployment

# Delete using YAML files
kubectl delete -f app-service.yaml
kubectl delete -f app-deployment.yaml
kubectl delete -f redis-service.yaml
kubectl delete -f redis-deployment.yaml

# Delete everything with a label
kubectl delete all -l app=visitor-app
```

---

## Part 4: Experiment and Learn

### Challenge 1: Add Environment Variables

Modify `app-deployment.yaml` to add a custom message:

```yaml
env:
- name: REDIS_HOST
  value: "redis-service"
- name: WELCOME_MESSAGE
  value: "Welcome to my K8s cluster!"
```

Update `app.py` to use it, rebuild the image, and redeploy.

### Challenge 2: Create a ConfigMap

Instead of hardcoding values, use a ConfigMap:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  redis_host: "redis-service"
  welcome_message: "Hello from ConfigMap!"
```

Reference it in your deployment:

```yaml
envFrom:
- configMapRef:
    name: app-config
```

### Challenge 3: Add Health Checks

Add liveness and readiness probes to your deployment:

```yaml
livenessProbe:
  httpGet:
    path: /
    port: 5000
  initialDelaySeconds: 10
  periodSeconds: 5
readinessProbe:
  httpGet:
    path: /
    port: 5000
  initialDelaySeconds: 5
  periodSeconds: 3
```

---

## Key Takeaways

**Docker:**
- Containers package apps with dependencies
- Dockerfiles define how to build images
- Images are immutable, containers are instances

**Kubernetes:**
- Pods are groups of containers
- Deployments manage Pods (scaling, updates)
- Services provide stable networking
- Labels connect everything together

**Workflow:**
1. Write code
2. Create Dockerfile
3. Build image
4. Create K8s YAML manifests
5. Deploy with kubectl
6. Monitor and scale

---

## Next Steps

1. **Learn about Persistent Storage**: Add a persistent volume for Redis
2. **Explore Ingress**: Route traffic based on hostnames/paths
3. **Try Helm**: Package manager for Kubernetes
4. **Set up monitoring**: Deploy Prometheus and Grafana
5. **Learn about Namespaces**: Organize resources
6. **Study security**: RBAC, Network Policies, Pod Security

## Resources

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
- Play with K8s: https://labs.play-with-k8s.com/

---

Good luck on your Kubernetes journey! 🚀
