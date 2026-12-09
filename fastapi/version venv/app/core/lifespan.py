from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.core.logging_config import get_logger
from app.core.database.database import engine

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """ Gère le démarrage et l'arrêt des applications """
    
    # Avant yield : démarrage de l'application
    logger.info("Application starting")

    try:
        logger.info("Application started successfully")
        
        yield
    except Exception:
        logger.exception("Application lifecycle error")
        raise
    finally:
        # Fermeture des ressources
        engine.dispose() # ferme les connexions SQLAlchemy
        logger.info("Application shutting down")