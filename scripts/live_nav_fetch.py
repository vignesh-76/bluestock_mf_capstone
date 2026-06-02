"""
Live NAV Data Fetcher
Fetches current NAV data from MFAPI for specified funds
"""

import requests
import pandas as pd
from pathlib import Path
from datetime import datetime
import time

# Fund details: (Fund Name, Scheme Code)
FUNDS = [
    ("HDFC Top 100 Direct", 125497),
    ("SBI Bluechip", 119551),
    ("ICICI Bluechip", 120503),
    ("Nippon Large Cap", 118632),
    ("Axis Bluechip", 119092),
    ("Kotak Bluechip", 120841),
]

BASE_URL = "https://api.mfapi.in/mf"
RAW_DATA_DIR = Path("data/raw")


def fetch_nav_data(scheme_code):
    """
    Fetch NAV data for a specific scheme from MFAPI
    
    Args:
        scheme_code (int): AMFI scheme code
        
    Returns:
        dict: JSON response with NAV data, or None if failed
    """
    try:
        url = f"{BASE_URL}/{scheme_code}"
        print(f"  🔄 Fetching from {url}...")
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        return response.json()
    
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Error fetching scheme {scheme_code}: {str(e)}")
        return None


def process_nav_data(data, fund_name, scheme_code):
    """
    Convert API response to DataFrame and save as CSV
    
    Args:
        data (dict): JSON response from MFAPI
        fund_name (str): Name of the fund
        scheme_code (int): Scheme code
        
    Returns:
        pd.DataFrame: Processed NAV data
    """
    if not data or "data" not in data:
        print(f"  ❌ No data returned for {fund_name}")
        return None
    
    try:
        nav_data = data.get("data", [])
        
        if not nav_data:
            print(f"  ⚠️  Empty data for {fund_name}")
            return None
        
        df = pd.DataFrame(nav_data)
        
        # Rename columns for consistency
        df.columns = ["date", "nav"]
        df["scheme_code"] = scheme_code
        df["fund_name"] = fund_name
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        
        # Reorder columns
        df = df[["date", "scheme_code", "fund_name", "nav"]]
        
        # Save to CSV
        filename = fund_name.lower().replace(" ", "_") + "_nav.csv"
        filepath = RAW_DATA_DIR / filename
        df.to_csv(filepath, index=False)
        
        print(f"  ✅ Saved {len(df)} records to {filename}")
        return df
    
    except Exception as e:
        print(f"  ❌ Error processing data for {fund_name}: {str(e)}")
        return None


def main():
    """
    Main function to fetch and save NAV data for all funds
    """
    print("\n" + "=" * 80)
    print("🚀 Starting Live NAV Data Fetch")
    print("=" * 80 + "\n")
    
    # Ensure data directory exists
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    all_dfs = []
    
    for fund_name, scheme_code in FUNDS:
        print(f"\n📊 Fetching {fund_name} (Code: {scheme_code})")
        
        # Fetch data
        data = fetch_nav_data(scheme_code)
        
        if data:
            # Process and save
            df = process_nav_data(data, fund_name, scheme_code)
            
            if df is not None:
                all_dfs.append(df)
        
        # Rate limiting - be respectful to the API
        time.sleep(1)
    
    # Combine all NAV data
    if all_dfs:
        combined_df = pd.concat(all_dfs, ignore_index=True)
        combined_filepath = RAW_DATA_DIR / "all_funds_nav_history.csv"
        combined_df.to_csv(combined_filepath, index=False)
        print(f"\n📦 Combined NAV data saved to all_funds_nav_history.csv ({len(combined_df)} records)")
    
    print("\n" + "=" * 80)
    print(f"✅ NAV fetch complete! ({len(all_dfs)} funds processed)")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
