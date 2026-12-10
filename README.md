# Hydraulic Valve Condition Classification

An end-to-end Python and PostgreSQL pipeline that ingests multi-rate hydraulic sensor telemetry into JSONB tables and classifies real-time valve health using a Random Forest model. Built for predictive maintenance, it detects early hydraulic degradation across four operational states—from optimal performance (100) to near-total failure (73)—to help prevent unplanned industrial downtime.

## Dataset & Attribution

This project uses the **Condition Monitoring of Hydraulic Systems** dataset from the UCI Machine Learning Repository, originally collected by the ZeMA (Center for Mechatronics and Automation Technology) in Saarbrücken, Germany.

* **Source:** [UCI Machine Learning Repository – Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems)
* **Creators:** Nikolai Helwig, Eliseo Pignanelli, and Andreas Schütze (2018)
* **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)

**Notes for preprocessing data**
* Raw data (sensor reading files) are located in `raw_model_data/`
* *CSV file used for model training (mean, median, and standard deviation) is located in `processed_data.csv`*
* *Training data consists of the mean, median, and standard deviation of each sensor per cycle.*

### Target Valve Condition Labels (`profile.txt`)
* **`100`:** Optimal switching behavior
* **`90`:** Small lag
* **`80`:** Severe lag
* **`73`:** Close to total failure

### Sensors
* **Pressure sensors** `(PS1-6)`
* **Motor power sensor** `(EPS1)`
* **Volume flow sensors** `(FS1/2)`
* **Temperature sensors** `(TS1-4)`
* **Vibration sensor** `(VS1)`
* **Efficiency factor** `(SE)`
* **Virtual cooling efficiency sensor** `(CE)`
* **Virtual cooling power sensor** `(CP)`


## Model Performance

The Random Forest baseline achieved **0.986 accuracy** and **0.983 macro F1** 
on the held-out test set. Stratified 10-fold cross-validation on the training data gave a 
mean accuracy of **0.980** and macro F1 of **0.974**, which is consistent with the 
baseline and indicates the result is stable across different data splits.

| Metric      | Baseline (Test Set) | Cross-Validation (10-Fold) |
|-------------|---------------------|----------------------------|
| Accuracy    | 0.986               | 0.980                      |
| Macro F1    | 0.983               | 0.974                      |
| Weighted F1 | 0.987               | 0.980                      |

## Live Sensor Data Simulation (`simulated_valve_readings.py`)

To simulate live telemetry from the hydraulic test rig without overfitting to static historical cycles, `simulated_valve_readings.py` generates realistic, randomized sensor payloads:

* **Synchronized Cycle Selection:** Selects a single random cycle index (`0–2204`) per run across all 17 hydraulic sensors (excluding `profile.txt`) so cross-sensor physical states remain consistent.
* **Proportional Gaussian Noise:** Calculates each sensor's baseline standard deviation and injects zero-centered Gaussian jitter (`loc=0.0`, `scale=0.05 * std`) across every time step in the cycle.
* **JSONB-Ready Output:** Formats the noisy readings into a dictionary keyed by lowercase sensor name (`ps1`, `ts1`, `vs1`, etc.) with standard Python `float` lists ready for PostgreSQL `JSONB` insertion.

### How Synthetic Readings Are Generated
Rather than replaying static historical rows verbatim, each simulated cycle introduces realistic sensor jitter while preserving physical operating ranges:

1. **Baseline Cycle Sampling:** A base operating cycle is selected from the raw sensor `.txt` files (`raw_model_data/`).
2. **Sensor-Specific Standard Deviation:** For each of the 17 sensors, the standard deviation ($\sigma$) is calculated across its historical readings to capture that sensor's natural signal variance.
3. **Scaled Gaussian Noise Injection:** Zero-mean Gaussian noise scaled to **5% of each sensor's standard deviation** ($\mathcal{N}(0, 0.05\sigma)$) is added across every sample in the cycle:
   $$\text{Simulated Signal} = \text{Baseline Cycle} + \mathcal{N}(0, 0.05 \cdot \sigma_{\text{sensor}})$$
4. **Structured Output:** Each sensor's noisy time-series array is converted into a standard Python list and mapped by lowercase sensor name (e.g., `"ps1"`, `"ce"`, `"vs1"`) inside a dictionary representing one complete cycle.


## Setup & Quickstart

### Prerequisites
* Python 3.10+
* PostgreSQL 14+

### Installation
1. **Clone the repository and activate a virtual environment:**
   ```bash
   git clone https://github.com/aschwir/valve_monitoring.git
   cd valve_monitoring
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
   
2. **Configure environment variables:**
   Create a `.env` file in the root directory with your PostgreSQL connection string:
   ```env
   DATABASE_URL=postgresql://username:password@localhost:5432/your_database
   ```

3. **Run the pipeline:**
   ```bash
   python main.py
   ```


## PostgreSQL Schema & Live Inference

* **Table Initialization (`db_init.py`):** Dynamically creates valve telemetry tables (`valve_1`, `valve_2`) using Psycopg 3 SQL identifiers. Each record includes a `BIGINT GENERATED ALWAYS AS IDENTITY` primary key, a `TIMESTAMPTZ` completion timestamp, and **17 `JSONB` columns** (`ps1`–`ps6`, `eps1`, `fs1`–`fs2`, `ts1`–`ts4`, `vs1`, `se`, `ce`, `cp`) to store multi-rate sensor arrays in a single row.
* **Real-Time Classification (`main.py`):** On startup, `main.py` initializes database tables and checks for existing processed data (`processed_data.csv`) and model artifacts (`valve_condition_model.joblib`) before running training. During live ingestion, each 60-second simulated cycle is written to PostgreSQL, aggregated (`mean`, `median`, `std`), and classified into one of the four valve condition states (`100`, `90`, `80`, `73`).

  
## Project Structure

* `main.py` — Application entry point and orchestration.
* `process_data.py` — Cleans raw sensor files and extracts cycle summary features (`mean`, `median`, `std`) for model training.
* `model_training.py` — Trains and serializes the Random Forest classifier (`valve_condition_model.joblib`).
* `db_init.py` — Initializes PostgreSQL tables and schema.
* `db_writer.py` — Handles database connections and writes sensor payloads.
* `db_retrieval.py` — Queries stored sensor records and operational states from PostgreSQL.
* `simulated_valve_readings.py` — Generates synthetic 60-second sensor cycles with scaled Gaussian noise.


## Project Roadmap

- [x] **Phase 1 — Telemetry & ML Engine:** Multi-rate sensor simulation, PostgreSQL `JSONB` historization, and real-time Random Forest valve classification (`100`, `90`, `80`, `73`).
- [ ] **Phase 2 — Live Monitoring Dashboard:** Real-time web dashboard displaying live sensor trends, multi-valve telemetry metrics, historical cycles, and active valve health alerts.


   