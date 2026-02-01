# Start your app container (linked to Redis)
# docker run -d --name app-container \
#  -e REDIS_HOST=redis-container \
#  -p 5000:5000 \
#  --link redis-container \
#  visitor-app:v1

# Visit http://localhost:5000 in your browser

# View logs
# docker logs app-container

# Stop and remove containers
# docker stop app-container redis-container
# docker rm app-container redis-container