"""Formatted output from Glamping World, the course database.

  python query_demo.py

If this prints three tables and no error, your connection and your packages are working.
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from tabulate import tabulate

from db import connect


def show(title, rows):
    print(title)
    if rows:
        print(tabulate([list(r.values()) for r in rows], headers=list(rows[0].keys()), tablefmt="github"))
    else:
        print("(no rows)")
    print()


try:
    conn = connect("gw")
except psycopg2.Error as e:
    raise SystemExit("Could not connect to Glamping World: " + str(e).strip())

with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
    cur.execute("SELECT current_database() AS database, current_user AS logged_in_as, now() AS server_time;")
    show("1. Who and where", cur.fetchall())

    cur.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name;
        """
    )
    show("2. The company's tables (public schema)", cur.fetchall())

    cur.execute(
        """
        SELECT product_id, name, category, sale_price, rental_price_day
        FROM products
        ORDER BY product_id
        LIMIT 5;
        """
    )
    show("3. First five products", cur.fetchall())

conn.close()
print("OK: formatted output from Glamping World.")
