import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.observability.metrics import HTTP_REQUESTS, HTTP_LATENCY

class PrometheusMiddleware(BaseHTTPMiddleware):
    """
    Middleware to intercept all HTTP requests and log metrics to Prometheus.
    """
    async def dispatch(self, request: Request, call_next):
        method = request.method
        # Simplify endpoint path to avoid cardinality explosion
        endpoint = request.url.path
        if endpoint.startswith("/api/v1/chat"):
            endpoint = "/api/v1/chat"
        
        start_time = time.perf_counter()
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            HTTP_REQUESTS.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
            raise e
            
        latency = time.perf_counter() - start_time
        
        HTTP_REQUESTS.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
        HTTP_LATENCY.labels(method=method, endpoint=endpoint).observe(latency)
        
        return response
