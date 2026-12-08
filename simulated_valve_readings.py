
import pandas as pd
from pathlib import Path
import numpy as np


def valve_reading_generator():
    base_dir = Path(__file__).parent / "raw_model_data"
    sorted_file_list = sorted(base_dir.glob("*.txt"))

    # random number generator
    # random int to select row of data that will be manipulated
    rng = np.random.default_rng()
    row = rng.integers(0,2205)
    # dictionary to store the new readings to send to the database
    readings_dict = {}


    # this randomly selects a row of readings for each sensor
    # adds noice to each of the readings by using a bell curve to generate noise
    # this is to take the place of live sensor data until live sensors can be bought and used.
    for f in sorted_file_list:
        if f.stem.lower() != "profile":
            temp_df = pd.read_csv(f,sep='\t',header=None)
            selected_readings = temp_df.iloc[row]
            sensor_noise_scale = temp_df.to_numpy().std() * 0.05
            noise = rng.normal(loc=0.0,scale=sensor_noise_scale,size=len(selected_readings))
            new_readings = selected_readings + noise
            readings_dict[f.stem.lower()] = new_readings.tolist()

    return readings_dict