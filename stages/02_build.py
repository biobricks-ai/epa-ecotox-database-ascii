import pandas as pd
import os
import glob

def find_file(name, download_dir):
    # recursive search for file with name (case insensitive)
    for root, dirs, files in os.walk(download_dir):
        for f in files:
            if name.lower() == f.lower():
                return os.path.join(root, f)
    return None

def load_table(name, download_dir):
    path = find_file(name + ".txt", download_dir)
    if path:
        print(f"Loading {path}...")
        try:
            # ECOTOX files are pipe delimited
            return pd.read_csv(path, sep='|', encoding='latin1', low_memory=False, on_bad_lines='skip')
        except Exception as e:
            print(f"Error loading {path}: {e}")
            return None
    else:
        print(f"Could not find table for {name}")
        return None

def build():
    download_dir = "download"
    brick_dir = "brick"
    os.makedirs(brick_dir, exist_ok=True)

    # Load main tables
    results = load_table("results", download_dir)
    tests = load_table("tests", download_dir)
    chemicals = load_table("chemicals", download_dir)
    species = load_table("species", download_dir)
    
    if results is None:
        print("No results table found.")
        return

    # Normalize columns
    results.columns = [c.lower() for c in results.columns]
    df = results

    if tests is not None:
        tests.columns = [c.lower() for c in tests.columns]
        if 'test_id' in df.columns and 'test_id' in tests.columns:
            print("Joining results with tests...")
            df = pd.merge(df, tests, on='test_id', how='left')

    if chemicals is not None:
        chemicals.columns = [c.lower() for c in chemicals.columns]
        # Check linking column
        # In ECOTOX, tests table usually has 'cas_number' or something similar.
        # Actually, let's check chemicals columns. Usually 'cas_number' is the key.
        # And tests table has 'test_cas' or 'cas_number'.
        # We need to inspect columns to be sure, but 'cas_number' is standard.
        
        # If 'cas_number' is not in df (which is results+tests), check if it's named differently.
        # Often in 'tests', it is 'test_cas'.
        if 'test_cas' in df.columns and 'cas_number' not in df.columns:
             df['cas_number'] = df['test_cas']
        
        if 'cas_number' in df.columns and 'cas_number' in chemicals.columns:
             print("Joining with chemicals...")
             # CAS numbers might need normalization (e.g. leading zeros, dashes). 
             # Usually in ECOTOX they are consistent strings.
             df = pd.merge(df, chemicals, on='cas_number', how='left')
        else:
            print(f"Could not join chemicals. Columns in df: {list(df.columns)}. Columns in chemicals: {list(chemicals.columns)}")

    if species is not None:
        species.columns = [c.lower() for c in species.columns]
        if 'species_number' in df.columns and 'species_number' in species.columns:
            print("Joining with species...")
            df = pd.merge(df, species, on='species_number', how='left')

    # Convert to parquet
    output_path = os.path.join(brick_dir, "data.parquet")
    print(f"Writing to {output_path}...")
    df.to_parquet(output_path, index=False)
    
    # Print columns for metadata creation
    print("Columns:", list(df.columns))

if __name__ == "__main__":
    build()
