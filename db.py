"""Shared connection helper for Assignment 5 (INSC 30823, Fall 2026).

Reads the connection details from the .env file in this folder.
  gw = Glamping World, the course database (read-only for you)
  my = your own Supabase project

You do not need to edit this file.
"""
import os
import sys

import psycopg2
from dotenv import load_dotenv

load_dotenv()  # reads .env from the folder you run the script in

PREFIX = {"gw": "GW", "my": "MY"}
LABEL = {"gw": "Glamping World (course database)", "my": "your own Supabase project"}


def settings(which):
    """Return the five connection values for 'gw' or 'my', or stop with a clear message."""
    if which not in PREFIX:
        sys.exit("Say which database: gw (Glamping World) or my (your own project).")
    p = PREFIX[which]
    values = {
        "user": os.getenv(p + "_USER"),
        "password": os.getenv(p + "_PASSWORD"),
        "host": os.getenv(p + "_HOST"),
        "port": os.getenv(p + "_PORT", "5432"),
        "dbname": os.getenv(p + "_DBNAME", "postgres"),
    }
    missing = [p + "_" + k.upper() for k, v in values.items() if not v]
    if missing:
        sys.exit(
            "Missing in .env: " + ", ".join(missing) + "\n"
            "Check that the file is named .env, that it is in the same folder as this script, "
            "and that each line looks like NAME=value with no spaces around the equals sign."
        )
    return values


def connect(which):
    """Open a connection to 'gw' or 'my'. Glamping World is opened read-only."""
    conn = psycopg2.connect(sslmode="require", connect_timeout=15, **settings(which))
    if which == "gw":
        conn.set_session(readonly=True)
    return conn
