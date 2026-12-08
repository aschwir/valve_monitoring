import os
import psycopg
from dotenv import load_dotenv
from psycopg import sql
from psycopg.types.json import Jsonb

load_dotenv()

readings = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15]
jsonb_readings = [Jsonb(v)for v in readings]

def readings_to_db(reading_dict,table_name):
    try:
        database_url = os.environ["DATABASE_URL"]
        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cur:
                query = sql.SQL("INSERT INTO {} ({} ) VALUES ({})").format(
                    sql.Identifier(table_name),
                    sql.SQL(", ").join(map(sql.Identifier,reading_dict.keys())),
                    sql.SQL(", ").join(sql.Placeholder() * len(reading_dict))
                )

                values = [Jsonb(v) for v in reading_dict.values()]
                cur.execute(query, values)
    except Exception as e:
        print(f"Error inserting data: {e}")