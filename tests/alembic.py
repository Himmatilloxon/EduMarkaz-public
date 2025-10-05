import asyncio
from sqlalchemy import inspect
from shared.database import get_engine

async def main():
    engine = get_engine()
    async with engine.begin() as conn:
        def do_inspect(sync_conn):
            insp = inspect(sync_conn)
            schemas = ["public", "auth_app", "edumanage", "edumarkaz", "eduquiz"]
            tables_by_schema = {schema: insp.get_table_names(schema=schema) for schema in schemas}
            version_tables = insp.get_table_names(schema="public")
            has_alembic_version = "alembic_version" in version_tables
            return tables_by_schema, has_alembic_version

        tables_by_schema, has_alembic_version = await conn.run_sync(do_inspect)

        print("=== Schemas found ===")
        for schema, tables in tables_by_schema.items():
            print(f"{schema}: {tables}")

        print("\n=== Version table ===")
        print(has_alembic_version)

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())