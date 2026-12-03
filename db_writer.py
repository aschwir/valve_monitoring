import os
import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

load_dotenv()

readings = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,15]
jsonb_readings = [Jsonb(v)for v in readings]

try:
    database_url = os.environ["DATABASE_URL"]
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            query = """
                    INSERT INTO valve_1(
                        ce,cp,eps1,fs1,fs2,ps1,ps2,ps3,ps4,ps5,ps6,se,ts1,ts2,ts3,ts4,vs1
                    )
                    VALUES(
                         %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                    )
                    RETURNING *;
            """
            cur.execute(query, jsonb_readings)
            inserted_row = cur.fetchone()
            print(inserted_row)
except Exception as e:
    print(f"Error fetching data: {e}")