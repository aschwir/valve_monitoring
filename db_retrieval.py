import os
from dotenv import load_dotenv
import psycopg
import numpy as np

load_dotenv()


def db_to_model():
    """Fetch the latest sensor cycle from valve_1, returning (id, sensor_readings, timestamp) or None."""
    try:
        database_url = os.environ["DATABASE_URL"]
        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cur:
                query = "Select * FROM valve_1 ORDER BY id DESC LIMIT 1"
                cur.execute(query)
                row = cur.fetchone()
                # Unpack primary key and timestamp, grouping all 17 sensor arrays in table order
                if row is not None:
                    data_id, *readings, date_time = row
                    return (data_id, readings, date_time)
                else:
                    return None
    except Exception as e:
        print(f"Error fetching data: {e}")
        raise


def calculate_data(data_list):
    """Compute mean, median, and sample standard deviation for each sensor array in a single cycle."""
    calculated_data = []

    for d in data_list:
        calculated_data.extend([np.mean(d), np.median(d), np.std(d)])

    return calculated_data

