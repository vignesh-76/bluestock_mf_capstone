"""
Data Ingestion Script
Reads all CSV files from data/raw directory and performs initial exploration
"""

from pathlib import Path
import pandas as pd
import sys

def load_and_explore_data(data_dir="data/raw"):
    """
    Load all CSV files from data_dir and print exploration details
    """
    data_path = Path(data_dir)
    
    if not data_path.exists():
        print(f"❌ Directory {data_dir} does not exist!")
        return None
    
    csv_files = list(data_path.glob("*.csv"))
    
    if not csv_files:
        print(f"⚠️  No CSV files found in {data_dir}")
        return None
    
    print(f"📁 Found {len(csv_files)} CSV files in {data_dir}\n")
    print("=" * 80)
    
    dataframes = {}
    
    for file_path in sorted(csv_files):
        print(f"\n📄 File: {file_path.name}")
        print("-" * 80)
        
        try:
            df = pd.read_csv(file_path)
            dataframes[file_path.stem] = df
            
            print(f"Shape: {df.shape}")
            print(f"\nData Types:")
            print(df.dtypes)
            print(f"\nFirst 5 rows:")
            print(df.head())
            print(f"\nMissing Values:")
            print(df.isnull().sum())
            print(f"\nBasic Statistics:")
            print(df.describe())
            
        except Exception as e:
            print(f"❌ Error reading {file_path.name}: {str(e)}")
            continue
    
    print("\n" + "=" * 80)
    print(f"\n✅ Successfully loaded {len(dataframes)} datasets\n")
    
    return dataframes


def save_ingestion_log(dataframes):
    """
    Save ingestion observations to a log file
    """
    log_file = Path("reports/data_ingestion_log.txt")
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(log_file, "w") as f:
        f.write("DATA INGESTION LOG\n")
        f.write("=" * 80 + "\n\n")
        
        for name, df in dataframes.items():
            f.write(f"Dataset: {name}\n")
            f.write(f"  - Shape: {df.shape}\n")
            f.write(f"  - Columns: {list(df.columns)}\n")
            f.write(f"  - Missing Values: {df.isnull().sum().to_dict()}\n")
            f.write(f"  - Data Types: {df.dtypes.to_dict()}\n\n")
    
    print(f"📝 Ingestion log saved to {log_file}")


if __name__ == "__main__":
    print("\n🚀 Starting Data Ingestion...\n")
    
    dataframes = load_and_explore_data()
    
    if dataframes:
        save_ingestion_log(dataframes)
        print("\n✅ Data ingestion complete!")
    else:
        print("\n❌ Data ingestion failed!")
        sys.exit(1)
