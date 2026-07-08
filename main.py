import time
import uuid
import logging
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

EMAIL = "23f2004445@ds.study.iitm.ac.in"

app = FastAPI()

START_TIME = time.time()

# Prometheus Counter
REQUEST_COUNTER = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

# Store last 1000 logs
LOGS = deque(maxlen=1000)

logging.basicConfig(level=logging.INFO)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())

    REQUEST_COUNTER.inc()

    log = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id,
    }

    LOGS.append(log)

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/work")
async def work(n: int = 1):
    total = 0
    for i in range(n):
        total += i

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
async def healthz():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
async def logs_tail(limit: int = 10):
    if limit < 0:
        limit = 0
    return list(LOGS)[-limit:]
