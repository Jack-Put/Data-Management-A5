"""Connection test for Assignment 5.

  python main.py gw    test the Glamping World connection
  python main.py my    test the connection to your own Supabase project
  python main.py       test both
"""
import sys

import psycopg2

from db import LABEL, connect


def test(which):
    print("Testing", LABEL[which], "...")
    try:
        conn = connect(which)
    except psycopg2.Error as e:
        print("  FAILED:", str(e).strip())
        return False
    with conn, conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user, now();")
        database, user, now = cur.fetchone()
        cur.execute("SHOW server_version;")
        version = cur.fetchone()[0]
    conn.close()
    print("  database :", database)
    print("  user     :", user)
    print("  server   : PostgreSQL", version)
    print("  time     :", now)
    print("  OK")
    return True


if __name__ == "__main__":
    targets = sys.argv[1:] or ["gw", "my"]
    results = [test(t) for t in targets]
    sys.exit(0 if all(results) else 1)
