import pandas as pd
import sys

try:
    df = pd.read_parquet("brick/data.parquet")
    print(f"ROW_COUNT:{len(df)}")
except Exception as e:
    print(f"Failed to read parquet: {e}")
    sys.exit(1)
