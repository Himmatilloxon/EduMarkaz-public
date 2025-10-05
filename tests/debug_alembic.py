"""
Debug script to check what Alembic can see from your models.
Run this to understand why autogenerate isn't detecting changes.
"""
import asyncio
from shared.database import get_engine, Base
from shared.app.models.loader import load_models


async def debug_alembic_detection():
    """Debug what models and tables Alembic can see."""

    print("🔍 Loading models...")
    load_models()

    print("\n📋 Models loaded by SQLAlchemy:")
    print(f"Total tables in metadata: {len(Base.metadata.tables)}")

    for table_name, table in Base.metadata.tables.items():
        schema = table.schema if table.schema else 'public'
        print(f"  - {schema}.{table.name} ({len(table.columns)} columns)")

        # Show first few columns
        for i, col in enumerate(table.columns):
            if i < 3:  # Show first 3 columns
                print(f"    • {col.name}: {col.type}")
            elif i == 3:
                print(f"    • ... and {len(table.columns) - 3} more columns")
                break

    print("\n🗄️  Checking database state...")
    engine = get_engine()

    async with engine.begin() as conn:
        from sqlalchemy import text

        # Check what schemas exist in DB
        schemas_result = await conn.execute(text("""
            SELECT schema_name 
            FROM information_schema.schemata 
            WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
            ORDER BY schema_name
        """))
        schemas = [row[0] for row in schemas_result.fetchall()]
        print(f"Database schemas: {schemas}")

        # Check what tables exist in each schema
        for schema in schemas:
            if schema in ['auth', 'storage', 'realtime', 'vault']:
                continue  # Skip system schemas

            tables_result = await conn.execute(text(f"""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = '{schema}' 
                ORDER BY table_name
            """))
            tables = [row[0] for row in tables_result.fetchall()]
            if tables:
                print(f"  Schema '{schema}': {len(tables)} tables")
                for table in tables[:5]:  # Show first 5 tables
                    print(f"    - {table}")
                if len(tables) > 5:
                    print(f"    - ... and {len(tables) - 5} more tables")
            else:
                print(f"  Schema '{schema}': empty")

        # Check alembic version table
        try:
            version_result = await conn.execute(text("SELECT version_num FROM alembic_version"))
            current_version = version_result.fetchone()
            if current_version:
                print(f"\n📌 Current Alembic version: {current_version[0]}")
            else:
                print("\n📌 No Alembic version found (fresh database)")
        except Exception as e:
            print(f"\n📌 No alembic_version table found: {e}")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(debug_alembic_detection())