import os
import socket

import redis
from fastapi import FastAPI

app = FastAPI(title="Compose demo")

# "redis" is the service name in compose.yaml, and Compose makes it work as a hostname
cache = redis.Redis(host=os.environ.get("REDIS_HOST", "redis"), port=6379)


@app.get("/")
def home():
    visits = cache.incr("visits")
    return {
        "message": "Hello from a Python web app started with Docker Compose",
        "visits": visits,
        "served_by_container": socket.gethostname(),
    }


@app.get("/health")
def health():
    return {"status": "ok", "redis_connected": cache.ping()}
