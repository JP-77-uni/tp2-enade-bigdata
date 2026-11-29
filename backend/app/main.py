from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.config import PROJECT_NAME
from app.routes import (
    auth,
    questions,
    cart,
    analytics,
    export
)


app = FastAPI(
    title=PROJECT_NAME,
    description=(
        "API distribuída para busca e indexação "
        "do acervo histórico de provas do ENADE."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(cart.router)
app.include_router(analytics.router)
app.include_router(export.router)


app.mount(
    "/metrics",
    make_asgi_app()
)


@app.get("/health")
def health():
    return {
        "status": "online",
        "service": "enade-api"
    }


@app.get("/")
def inicio():
    return {
        "projeto": PROJECT_NAME,
        "documentacao": "/docs",
        "saude": "/health"
    }