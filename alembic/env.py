import asyncio
import os
from logging.config import fileConfig
from alembic import context
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncEngine

from shared.database import get_engine, Base
from shared.app.models.loader import load_models

# Load .env variables
load_dotenv()

# Load all models so Alembic sees them
load_models()

import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger("alembic.autogenerate").setLevel(logging.DEBUG)


# Alembic Config
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError("DATABASE_URL is not set in .env")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    engine: AsyncEngine = get_engine()
    print(f"🔧 Alembic using engine: {engine}")
    print(f"🔧 Engine connect_args: {engine.url} | Dialect: {engine.dialect}")

    async def do_migrations():
        async with engine.begin() as conn:
            await conn.run_sync(setup_migration_context)
        await engine.dispose()  # Clean up the engine properly

    def include_name(name, type_, parent_names):
        # Prevent dropping/recreating schemas themselves
        if type_ == "schema":
            return name in {"public", "auth_app", "edumanage", "edumarkaz", "eduquiz"}  # add all your schemas here
        return True

    def setup_migration_context(sync_conn):
        context.configure(
            connection=sync_conn,
            target_metadata=target_metadata,
            compare_type=True,
            include_name=include_name,
            version_table_schema="public",
            render_as_batch=False,
        )
        with context.begin_transaction():
            context.run_migrations()
            # ✅ Clear prepared statement cache
            context.get_context().impl._prepared = set()

    asyncio.run(do_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()