import pandas as pd
from pathlib import Path

def process_data():
    """Aggregate raw sensor cycles into processed_data.csv for offline model training only."""

    # Fixed feature column order matching the alphabetical sensor sort (17 sensors x 3 stats + target)
    df_headers = ['ce_mean', 'ce_median', 'ce_std', 'cp_mean', 'cp_median', 'cp_std',
               'eps1_mean', 'eps1_median', 'eps1_std', 'fs1_mean', 'fs1_median', 'fs1_std',
               'fs2_mean', 'fs2_median', 'fs2_std', 'ps1_mean', 'ps1_median', 'ps1_std',
               'ps2_mean', 'ps2_median', 'ps2_std', 'ps3_mean', 'ps3_median', 'ps3_std',
               'ps4_mean', 'ps4_median', 'ps4_std', 'ps5_mean', 'ps5_median', 'ps5_std',
               'ps6_mean', 'ps6_median', 'ps6_std', 'se_mean', 'se_median', 'se_std',
               'ts1_mean', 'ts1_median', 'ts1_std', 'ts2_mean', 'ts2_median', 'ts2_std',
               'ts3_mean', 'ts3_median', 'ts3_std', 'ts4_mean', 'ts4_median', 'ts4_std',
               'vs1_mean', 'vs1_median', 'vs1_std',"Target Values"]

    # Sort case-insensitively so sensor columns align identically with df_headers across OSes
    base_dir = Path(__file__).parent/"raw_model_data"
    data_file_list = sorted(base_dir.glob("*.txt"),key = lambda t: t.name.lower())

    processed_dataframe = pd.DataFrame()
    target_values_df = pd.DataFrame()


    if not data_file_list:
        raise FileNotFoundError(f"No .txt sensor files found in {base_dir}")

    # Aggregate each sensor cycle into mean, median, and std; extract valve condition from profile.txt (col 1)
    for f in data_file_list:
        if f.name.lower() != "profile.txt":
           temp_df = pd.read_csv(f, sep='\t',header=None)
           processed_dataframe= pd.concat([processed_dataframe,temp_df.mean(axis=1),temp_df.median(axis=1),temp_df.std(axis=1)],axis=1,ignore_index=True)
        elif f.name.lower() == "profile.txt":
            target_values = pd.read_csv(f, sep='\t',header=None)
            target_values_df = target_values[1]
        else:
            continue

    # Combine features with target labels and save the training dataset
    processed_dataframe = pd.concat([processed_dataframe,target_values_df],axis=1)
    processed_dataframe.columns = df_headers
    processed_dataframe.to_csv(base_dir.parent/"processed_data.csv",index=False)

