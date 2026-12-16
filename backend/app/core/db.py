import importlib
import pkgutil

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def import_all_models() -> None:
    """Import every app/modules/<name>/models.py so Base knows all tables.

    Used by main.py (create tables in dev) and alembic/env.py (autogenerate).
    Nobody needs to edit this file when they add a module.
    """
    import app.modules as modules_pkg

    for mod in pkgutil.iter_modules(modules_pkg.__path__):
        if not mod.ispkg:
            continue
        try:
            importlib.import_module(f"app.modules.{mod.name}.models")
        except ModuleNotFoundError as e:
            # Modules without a models.py (finance, plans, lenders) are fine.
            if e.name != f"app.modules.{mod.name}.models":
                raise
