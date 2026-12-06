"""Run SQL from the Codespace terminal and print the result as text.

  python run_sql.py gw "SELECT count(*) FROM products;"     one statement, in quotes
  python run_sql.py my step1.sql                            every statement in a .sql file

gw = Glamping World (read-only).  my = your own Supabase project.

To keep the output for your submission, add this to the end of the command:
  | tee -a output.txt
"""
import os
import sys

import psycopg2
from tabulate import tabulate

from db import LABEL, connect


def split_statements(text):
    """Split SQL text on semicolons, ignoring semicolons inside quotes and -- comments."""
    out, buf, i, quote = [], [], 0, None
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == quote:
                if i + 1 < len(text) and text[i + 1] == quote:   # doubled quote inside a string
                    buf.append(text[i + 1]); i += 1
                else:
                    quote = None
        elif ch in ("'", '"'):
            quote = ch; buf.append(ch)
        elif ch == "-" and text[i:i + 2] == "--":
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        elif ch == ";":
            out.append("".join(buf).strip()); buf = []
        else:
            buf.append(ch)
        i += 1
    out.append("".join(buf).strip())
    return [s for s in out if s]


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in LABEL:
        sys.exit(__doc__)
    which, arg = sys.argv[1], sys.argv[2]
    if arg.lower().endswith(".sql"):
        if not os.path.exists(arg):
            sys.exit("File not found: " + arg)
        with open(arg, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = arg
    statements = split_statements(text)
    if not statements:
        sys.exit("No SQL statement found.")

    try:
        conn = connect(which)
    except psycopg2.Error as e:
        sys.exit("Could not connect to " + LABEL[which] + ": " + str(e).strip())

    print("=== " + LABEL[which] + " ===")
    try:
        with conn.cursor() as cur:
            for n, sql in enumerate(statements, 1):
                print("\n-- statement %d" % n)
                print(sql + ";")
                cur.execute(sql)
                if cur.description:   # the statement returned rows
                    rows = cur.fetchall()
                    print(tabulate(rows, headers=[d[0] for d in cur.description], tablefmt="github"))
                    print("(%d row%s)" % (len(rows), "" if len(rows) == 1 else "s"))
                else:
                    print(cur.statusmessage)
        conn.commit()
    except psycopg2.Error as e:
        conn.rollback()
        print("ERROR: " + str(e).strip())
        print("Nothing from this run was saved.")
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
