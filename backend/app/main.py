from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.router import api_router


def create_app() -> FastAPI:
    app = FastAPI(title="Printing Press API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/api/v1/health")
    async def health():
        return {"status": "ok", "version": "0.1.0"}

    return app


app = create_app()
