"""Check whether pg_trgm extension is available and enabled."""
import asyncio, sys
sys.stdout.reconfigure(encoding="utf-8")

async def main():
    import asyncpg
    conn = await asyncpg.connect("postgresql://postgres:postgres@localhost:5433/phonebook")
    available = await conn.fetchval(
        "SELECT default_version FROM pg_available_extensions WHERE name = 'pg_trgm'"
    )
    print("pg_trgm available:", available)
    enabled = await conn.fetchval(
        "SELECT extname FROM pg_extension WHERE extname = 'pg_trgm'"
    )
    print("pg_trgm enabled:", enabled)
    await conn.close()

asyncio.run(main())
