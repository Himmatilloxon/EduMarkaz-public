# backend/database.py
import logging
import traceback
from typing import Any, AsyncGenerator

from dotenv import load_dotenv
import os

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from sqlalchemy import event


load_dotenv()

logger = logging.getLogger(__name__)

Base = declarative_base(cls=AsyncAttrs)

# Control DB verbosity via env var (default: false)
VERBOSE_DB_LOGS = os.getenv("VERBOSE_DB_LOGS", "false").lower() == "true"
SEARCH_PATH = os.getenv("SEARCH_PATH", "auth_app, edumanage, eduquiz, public")

def get_engine():
    DATABASE_URL = os.getenv("DATABASE_URL")
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is not set in the environment variables.")

    connect_args = {"statement_cache_size": 0}
    execution_options = {"compiled_cache": None}

    if VERBOSE_DB_LOGS:
        logger.info(f"Creating engine with connect_args={connect_args}")
        logger.info("Stack trace for engine creation:\n" + "".join(traceback.format_stack()))

    engine = create_async_engine(
        DATABASE_URL,
        echo=False,
        connect_args=connect_args,
        execution_options=execution_options,
        poolclass=NullPool,
    )

    @event.listens_for(engine.sync_engine, "connect")
    def set_search_path(dbapi_connection, connection_record):  # type: ignore[no-redef]
        try:
            search_sql = f"SET search_path TO {SEARCH_PATH}"

            # Prefer using a cursor if available, but don't rely on context manager protocol
            try:
                cursor = dbapi_connection.cursor()
            except Exception:
                cursor = None

            if cursor is not None:
                try:
                    cursor.execute(search_sql)
                finally:
                    try:
                        cursor.close()
                    except Exception:
                        pass

            else:
                # Some drivers (or their adapters) allow direct execution on the connection
                dbapi_connection.execute(search_sql)

        except Exception as e:
            # Don't crash the app for this; just log it
            logger.warning(f"Failed to set search_path to '{SEARCH_PATH}': {e}")

    return engine

engine = get_engine()

async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def get_db() -> AsyncGenerator[AsyncSession | Any, Any]:
    if VERBOSE_DB_LOGS:
        logger.info("Creating new async DB session")
        logger.info("Stack trace for session creation:\n" + "".join(traceback.format_stack()))
    async with async_session() as session:
        try:
            yield session
        except Exception:
            try:
                await session.rollback()
            except Exception as e:
                logger.warning(f"⚠️ Rollback failed: {e}")
            raise
        finally:
            try:
                await session.close()
            except Exception as e:
                logger.warning(f"⚠️ Session close failed: {e}")
