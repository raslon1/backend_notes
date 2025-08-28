import time
import uuid
from fastapi import Request
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        
        start_time = time.time()
        
        method = request.method
        url = str(request.url)
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(
            f"REQUEST | {request_id} | {method} {url} | Client: {client_ip}"
        )
        
        request.state.request_id = request_id
        
        try:
            response = await call_next(request)
            
            process_time = time.time() - start_time
            
            logger.info(
                f"RESPONSE | {request_id} | {method} {url} | "
                f"Status: {response.status_code} | "
                f"Time: {process_time:.4f}s"
            )
            
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            
            logger.error(
                f"ERROR | {request_id} | {method} {url} | "
                f"Error: {str(e)} | Time: {process_time:.4f}s"
            )
            
            raise