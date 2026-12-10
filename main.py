import sys
import time
from pathlib import Path
import joblib

from db_init import create_table
from db_retrieval import db_to_model, calculate_data
from model_training import model_training
from process_data import process_data
from simulated_valve_readings import valve_reading_generator
from db_writer import readings_to_db
import pandas as pd

# Resolve paths relative to this script's directory
processed_data_file = Path(__file__).parent / "processed_data.csv"
trained_model_file = Path(__file__).parent / "valve_condition_model.joblib"

table_names = ["valve_1","valve_2"]

for t in table_names:
    try:
        create_table(t)
    except Exception:
        sys.exit(1)

# Ensure processed training data exists before model initialization
if not processed_data_file.exists():
    print("Processing data...")
    try:
        process_data()
        print("Processing complete.")
    except Exception as e:
        print(f"An error processing the data: {e}")
        sys.exit(1)

# Train and persist the baseline model if no saved artifact is found
if not trained_model_file.exists():
    print("Training model...")
    try:
        model_training()
        print("Training complete.")
    except Exception as e:
        print(f"An error training the model: {e}")
        sys.exit(1)

# Load model once before the loop to avoid repeated disk I/O
model  = joblib.load(trained_model_file)

# Continuous monitoring loop: ingest readings, extract cycle features, and predict
while True:
    try:

        readings = valve_reading_generator()
        readings_to_db(readings,"valve_1")
        sensor_data = db_to_model()

        # Aggregate mean, median, and std across a single sensor cycle
        data_for_model = [calculate_data(sensor_data[1])]

        # Align DataFrame columns to training feature names to prevent order mismatch
        features_df = pd.DataFrame(data_for_model,columns=model.feature_names_in_)
        prediction = model.predict(features_df)
        classification = int(prediction[0])

        match  classification:
            case 100:
                print(f"Valve operating at peak efficiency: Condition classification {classification}")
            case 90:
                print(f"Valve operating at an acceptable production level: Condition classification {classification}")
            case 80:
                print(f"Valve degradation identified: Condition classification {classification}")
            case 73:
                print(f"Valve failing! Alert maintenance department: Condition classification {classification}")
            case _:
                print(f"Valve condition unknown")

        # Poll every 60 seconds to match the cycle ingestion rate
        time.sleep(60)
    except Exception as e:
        print(f"An error reading the data: {e}")
