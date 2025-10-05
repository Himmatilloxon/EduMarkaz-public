# /shared/models/loader.py
import importlib
import pkgutil
import logging

logger = logging.getLogger(__name__)

# Root packages to scan for models
ROOT_PACKAGES = [
    "shared.models",
    "edumarkaz_backend.app.models",
    "edumanage_backend.app.models",
    "eduquiz_backend.app.models",
]

def import_submodules(package_name: str):
    """Recursively import all submodules in a package."""
    try:
        package = importlib.import_module(package_name)
    except ModuleNotFoundError as e:
        logger.warning(f"Package {package_name} not found: {e}")
        return

    if hasattr(package, "__path__"):
        for _, name, is_pkg in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
            try:
                importlib.import_module(name)
                logger.debug(f"Imported {name}")
            except Exception as e:
                logger.error(f"Failed to import {name}: {e}")

def load_models():
    """
    Import all models so SQLAlchemy registers them.
    Alembic will detect changes across schemas automatically.
    """
    for root in ROOT_PACKAGES:
        import_submodules(root)
    logger.info("✅ All models loaded for SQLAlchemy metadata")
