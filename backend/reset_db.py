from database import engine
from sqlalchemy import text

with engine.connect() as conn:
    print("⚠️ Dropping all tables including alembic_version...")
    conn.execute(text("DROP SCHEMA public CASCADE;"))
    conn.execute(text("CREATE SCHEMA public;"))
    conn.commit()
    print("✅ Schema reset!")
