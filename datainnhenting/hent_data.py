import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def koble_til_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

def hent_loans():
    conn = koble_til_db()
    df = pd.read_sql_query("SELECT * FROM public.loans", conn)
    conn.close()
    return df

def hent_orders():
    conn = koble_til_db()
    df = pd.read_sql_query("SELECT * FROM public.orders", conn)
    conn.close()
    return df

def hent_users():
    conn = koble_til_db()
    df = pd.read_sql_query("SELECT * FROM public.users", conn)
    conn.close()
    return df

def hent_transactions():
    """Hent transaksjoner fra public.transactions.

    Forventet kolonne for kobling mot orders: `orderId` (eller `order_id`).
    """
    conn = koble_til_db()
    df = pd.read_sql_query("SELECT * FROM public.transactions", conn)
    conn.close()
    return df
