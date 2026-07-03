"""Post-optimization DB audit: confirm indexes and new query plans."""
import asyncio, sys
sys.stdout.reconfigure(encoding="utf-8")


async def main():
    import asyncpg
    conn = await asyncpg.connect("postgresql://postgres:postgres@localhost:5433/phonebook")

    print("=== All indexes on contacts ===")
    rows = await conn.fetch(
        """
        SELECT indexname, indexdef
        FROM pg_indexes
        WHERE tablename = 'contacts'
        ORDER BY indexname
        """
    )
    for r in rows:
        print(f"  {r['indexname']}:")
        print(f"    {r['indexdef']}")
        print()

    sep = "-" * 60

    print(f"{sep}\n=== EXPLAIN: paginated list (no search) — expects Index Scan ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT id, name, phone_number, email, address, created_at
        FROM contacts
        ORDER BY created_at DESC
        LIMIT 10 OFFSET 0
        """
    ):
        print(" ", row[0])

    print(f"\n{sep}\n=== EXPLAIN: COUNT(*) no search — expects Index Only Scan on PK ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT COUNT(*) FROM contacts
        """
    ):
        print(" ", row[0])

    print(f"\n{sep}\n=== EXPLAIN: ILIKE search — expects Bitmap Index Scan (trgm) ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT id, name, phone_number, email, address, created_at
        FROM contacts
        WHERE name ILIKE '%john%' OR phone_number ILIKE '%john%'
        ORDER BY created_at DESC
        LIMIT 10 OFFSET 0
        """
    ):
        print(" ", row[0])

    print(f"\n{sep}\n=== EXPLAIN: COUNT with search — expects trgm index ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT COUNT(*) FROM contacts
        WHERE name ILIKE '%john%' OR phone_number ILIKE '%john%'
        """
    ):
        print(" ", row[0])

    print(f"\n{sep}\n=== EXPLAIN: exists_by_phone (literal 1) ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT 1 FROM contacts WHERE phone_number = '+14155551234'
        """
    ):
        print(" ", row[0])

    print(f"\n{sep}\n=== EXPLAIN: suggestions (GIN trgm) ===")
    for row in await conn.fetch(
        """
        EXPLAIN (ANALYZE false, COSTS true, FORMAT TEXT)
        SELECT DISTINCT name FROM contacts
        WHERE name ILIKE '%john%'
        ORDER BY name LIMIT 10
        """
    ):
        print(" ", row[0])

    await conn.close()


asyncio.run(main())
