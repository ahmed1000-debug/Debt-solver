import importlib
import logging
import pkgutil
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.modules as modules_pkg
from app.core.config import settings
from app.core.db import Base, engine, import_all_models
from app.core.errors import register_error_handlers

log = logging.getLogger("debt_solver")


def include_all_routers(app: FastAPI) -> None:
    """Include every app/modules/<name>/router.py that defines `router`.

    Nobody edits this file to add a module: create router.py and it is picked up.
    """
    for mod in pkgutil.iter_modules(modules_pkg.__path__):
        if not mod.ispkg:
            continue
        name = f"app.modules.{mod.name}.router"
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name == name:
                continue  # module has no router.py (e.g. finance)
            raise
        router = getattr(module, "router", None)
        if router is not None:
            app.include_router(router)
            log.info("Included router from %s", name)


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.CREATE_TABLES_ON_STARTUP:
        Base.metadata.create_all(bind=engine)  # dev only; Alembic is the real path
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Debt Solver API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    import_all_models()
    include_all_routers(app)

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    return app


app = create_app()
