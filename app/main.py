# main.py
# Application entry point.
# Creates the FastAPI app, registers routers, configures middleware.

import os

from fastapi import FastAPI

from app.routers.users import router as users_router

app = FastAPI(
    title="User Service",
    version="1.0.0",
    description="Manages users — create, read, delete.",
)

# Register routers
app.include_router(users_router)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    """
    Health check endpoint.
    Load balancer and Kubernetes liveness probe calls this.
    Returns 200 if service is up.
    """
    return {"status": "ok", "service": "user-svc"}
