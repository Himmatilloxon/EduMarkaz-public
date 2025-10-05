from shared.configs.logging_config import setup_logging
setup_logging()

import logging
from eduquiz_backend.app.core.app_factory import create_eduquiz_app
from shared.app.models.loader import load_models

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Load all models (shared + apps)
load_models()

# Create FastAPI app
app = create_eduquiz_app()

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "EduQuiz"}

@app.get("/")
def read_root():
    logger.info("🔥 EduQuiz API is running")
    return {"message": "Welcome to the EduQuiz API"}
