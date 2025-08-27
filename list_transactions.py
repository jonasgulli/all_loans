import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cur = conn.cursor()
cur.execute("""
SELECT column_name, ordinal_position, data_type
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'transactions'
ORDER BY ordinal_position
""")
rows = cur.fetchall()
print("Kolonner i public.transactions:")
for col, pos, dtype in rows:
    print(f"{pos}: {col} ({dtype})")
cur.close()
conn.close()
