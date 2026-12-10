import os
import psycopg
from psycopg import sql
from dotenv import load_dotenv

# load variable in the .env into the os environment to be used
load_dotenv()

def create_table(table_name):
    """Create a PostgreSQL table with JSONB columns for the 17 hydraulic sensors if it does not already exist.

       Args:
           table_name (str): Name of the valve table to create (e.g., "valve_1").
       """
    try:
        # database url to connect
        database_url = os.environ['DATABASE_URL']
        if not table_name or not table_name.strip():
            raise ValueError("No valid table name provided")

        # open the connection to work with the valve db
        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cur:
                 # better than f string / prevention of sql injection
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
                   """).format(sql.Identifier(table_name))

                 cur.execute(query)
                 print(f"Table created successfully: {table_name}")
    except Exception as e:
        print(f"Database setup error: {e}")
        raise