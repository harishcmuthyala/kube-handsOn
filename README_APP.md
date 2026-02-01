# Kubernetes & Docker Demo Project

A hands-on project to learn Kubernetes and Docker by deploying a visitor counter web application.

## Quick Start Guide

### Prerequisites
1. Install Docker Desktop
2. Enable Kubernetes in Docker Desktop (Settings → Kubernetes → Enable Kubernetes)
3. Verify installation:
   ```bash
   docker --version
   kubectl version --client
   kubectl cluster-info
   ```

### Step 1: Build the Docker Image

```bash
cd k8s-demo
docker build -t visitor-app:v1 .
```

Verify the image was created:
```bash
docker images | grep visitor-app
```

### Step 2: Deploy Redis

```bash
# Deploy Redis
kubectl apply -f redis-deployment.yaml
kubectl apply -f redis-service.yaml

# Verify Redis is running
kubectl get pods -l app=redis
kubectl get service redis-service
```

### Step 3: Deploy the Web Application

```bash
# Deploy the app
kubectl apply -f app-deployment.yaml
kubectl apply -f app-service.yaml

# Watch pods start up
kubectl get pods -l app=visitor-app -w
```

Press Ctrl+C to stop watching.

### Step 4: Access the Application

```bash
# Check the service
kubectl get service visitor-app-service

# The app should be available at:
# http://localhost
```

Open your browser and visit `http://localhost`

You should see a visitor counter that increments each time you refresh!

## Explore and Learn

### View running pods
```bash
kubectl get pods
kubectl get pods -o wide  # More details
```

### Check logs
```bash
# Get pod name first
kubectl get pods -l app=visitor-app

# View logs (replace <pod-name> with actual pod name)
kubectl logs <pod-name>

# Follow logs in real-time
kubectl logs -f <pod-name>
```

### Scale the application
```bash
# Scale to 5 replicas
kubectl scale deployment visitor-app-deployment --replicas=5

# Watch pods scale up
kubectl get pods -l app=visitor-app -w

# Scale back down
kubectl scale deployment visitor-app-deployment --replicas=3
```

### Get a shell inside a pod
```bash
# Replace <pod-name> with actual pod name
kubectl exec -it <pod-name> -- /bin/sh

# Inside the pod, you can run:
ls -la
env
exit
```

### View all resources
```bash
kubectl get all
```

## Understanding What You Deployed

### Architecture
```
Internet/Browser
      ↓
LoadBalancer Service (visitor-app-service)
      ↓
3x Web App Pods (Flask)
      ↓
ClusterIP Service (redis-service)
      ↓
1x Redis Pod (Cache)
```

### Components

1. **Dockerfile**: Defines how to build the app container
2. **redis-deployment.yaml**: Creates Redis pod(s)
3. **redis-service.yaml**: Provides stable network endpoint for Redis
4. **app-deployment.yaml**: Creates web app pods with 3 replicas
5. **app-service.yaml**: Exposes web app to the outside world

### Key Concepts

- **Pod**: Smallest unit, contains one or more containers
- **Deployment**: Manages pods, handles scaling and updates
- **Service**: Provides stable networking to access pods
- **Replica**: Number of identical pods to run

## Experiment

### Try modifying the code:

1. Edit `app.py` to change the message
2. Rebuild the image:
   ```bash
   docker build -t visitor-app:v2 .
   ```
3. Update the deployment:
   ```bash
   kubectl set image deployment/visitor-app-deployment visitor-app=visitor-app:v2
   ```
4. Watch the rolling update:
   ```bash
   kubectl rollout status deployment/visitor-app-deployment
   ```

### Try breaking things (to learn):

1. Delete a pod and watch it automatically recreate:
   ```bash
   kubectl delete pod <pod-name>
   kubectl get pods -w
   ```

2. See what happens when you scale to 0:
   ```bash
   kubectl scale deployment visitor-app-deployment --replicas=0
   ```

## Cleanup

When you're done experimenting:

```bash
# Delete all resources
kubectl delete -f app-service.yaml
kubectl delete -f app-deployment.yaml
kubectl delete -f redis-service.yaml
kubectl delete -f redis-deployment.yaml

# Or delete everything with one command
kubectl delete all -l app=visitor-app
kubectl delete all -l app=redis

# Verify cleanup
kubectl get all
```

## Troubleshooting

### Pods not starting?
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

### Can't access the app?
```bash
kubectl get services
# Make sure visitor-app-service shows EXTERNAL-IP as localhost
```

### Image pull errors?
Make sure you built the image with the exact tag:
```bash
docker build -t visitor-app:v1 .
```

## Next Steps

1. Read the full tutorial in `kubernetes-docker-tutorial.md`
2. Try adding a ConfigMap for configuration
3. Add persistent storage for Redis
4. Explore Kubernetes dashboard
5. Learn about namespaces and resource quotas

Happy learning! 🚀