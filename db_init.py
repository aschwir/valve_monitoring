import os

import psycopg
from psycopg import sql
from dotenv import load_dotenv

# load variable in the .env into the os environment to be used
load_dotenv()

table_names = ["valve_1","valve_2"]

try:
    # database url to connect
    database_url = os.environ['DATABASE_URL']

    # open the connection to work with the valve db
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
         for table in table_names:
             query = sql.SQL("""
                                    CREATE TABLE IF NOT EXISTS {}(
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    ce JSONB NOT NULL,
                    cp JSONB NOT NULL,
                    eps1 JSONB NOT NULL,
                    fs1 JSONB NOT NULL,
                    fs2 JSONB NOT NULL,
                    ps1 JSONB NOT NULL,
                    ps2 JSONB NOT NULL,
                    ps3 JSONB NOT NULL,
                    ps4 JSONB NOT NULL,
                    ps5 JSONB NOT NULL,
                    ps6 JSONB NOT NULL,
                    se JSONB NOT NULL,
                    ts1 JSONB NOT NULL,
                    ts2 JSONB NOT NULL,
                    ts3 JSONB NOT NULL,
                    ts4 JSONB NOT NULL,
                    vs1 JSONB NOT NULL,
                    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
               """).format(sql.Identifier(table)) # better than f string/ prevention of sql injection

             cur.execute(query)
             print(f"Table created successfully: {table}")
except KeyError as e:
    print(f"No connection string provided: {e}")