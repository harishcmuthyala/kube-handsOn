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