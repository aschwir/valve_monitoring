from pathlib import Path

import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
import pandas as pd

def model_training():
    """Train a balanced Random Forest classifier on processed_data.csv, log test metrics, and save the model artifact."""

    # Path to pre-aggregated cycle features (mean, median, and std per sensor)
    data_file_path = Path(__file__).parent/"processed_data.csv"
    data = pd.read_csv(data_file_path)

    # Separate features from target valve condition labels (100, 90, 80, 73)
    x = data.drop(columns=['Target Values'])
    y = data['Target Values']

    # Stratify preserves class proportions across splits; random_state keeps benchmarks reproducible
    x_train, x_test, y_train, y_test = train_test_split(x,y,test_size=0.2,random_state=40,stratify=y)

    # Balance class weights to handle uneven sample counts across valve degradation states
    rfc = RandomForestClassifier(random_state=40, class_weight="balanced")
    rfc.fit(x_train,y_train)

    y_predictions = rfc.predict(x_test)

    # Log baseline classification metrics on the held-out test split
    print("Baseline Scores")
    print("  Accuracy:   ", round(accuracy_score(y_test, y_predictions), 3))
    print("  Macro F1:   ", round(f1_score(y_test, y_predictions, average="macro"), 3))
    print("  Weighted F1:", round(f1_score(y_test, y_predictions, average="weighted"), 3))

    # Persist the trained model to disk so the monitoring loop can load it once at startup
    model_file_path = Path(__file__).parent / "valve_condition_model.joblib"
    joblib.dump(rfc, model_file_path)

