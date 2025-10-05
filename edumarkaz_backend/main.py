from shared.configs.logging_config import setup_logging
setup_logging()

import logging
from edumarkaz_backend.app.core.app_factory import create_edumarkaz_app
from shared.app.models.loader import load_models

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Load all models (shared + apps) so Alembic sees them
load_models()

# Create FastAPI app
app = create_edumarkaz_app()

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "EduMarkaz"}

@app.get("/")
def read_root():
    logger.info("🔥 EduMarkaz API is running")
    return {"message": "Welcome to the EduMarkaz API"}
