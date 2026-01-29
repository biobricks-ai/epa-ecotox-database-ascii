import pandas as pd
import sys

try:
    df = pd.read_parquet("brick/data.parquet")
    print(f"Successfully read parquet. Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
except Exception as e:
    print(f"Failed to read parquet: {e}")
    sys.exit(1)
