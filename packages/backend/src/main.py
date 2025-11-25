"""
Context-First Platform API

FastAPI application entry point.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.domain.exceptions import DomainException
from src.infrastructure.config.database import DatabaseConfig
from src.interfaces.api.middleware.error_handler import (
    domain_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
)
from src.interfaces.api.v1 import projects, demands


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events for MongoDB connection.
    """
    # Startup: Connect to MongoDB
    await DatabaseConfig.connect()

    yield

    # Shutdown: Disconnect from MongoDB
    await DatabaseConfig.disconnect()


app = FastAPI(
    title="Context-First API",
    version="0.1.0",
    description="AI Development Governance & Orchestration Platform",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(DomainException, domain_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# API Routers
app.include_router(projects.router)
app.include_router(demands.router)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "context-first-api"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Context-First API",
        "version": "0.1.0",
        "docs": "/docs",
    }
