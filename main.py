import sys
from pathlib import Path

from model_training import model_training
from process_data import process_data

processed_data_file = Path(__file__).parent / "processed_data.csv"
trained_model_file = Path(__file__).parent / "valve_condition_model.joblib"

if not processed_data_file.exists():
    print("Processing data...")
    try:
        process_data()
        print("Processing complete.")
    except Exception as e:
        print(f"An error processing the data: {e}")
        sys.exit(1)

if not trained_model_file.exists():
    print("Training model...")
    try:
        model_training()
        print("Training complete.")
    except Exception as e:
        print(f"An error training the model: {e}")

