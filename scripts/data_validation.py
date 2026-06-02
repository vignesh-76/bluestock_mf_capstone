"""
Data Validation and Exploration Script
Identifies data quality issues and validates data integrity
"""

import pandas as pd
from pathlib import Path
import sys

def check_missing_values(df, dataset_name):
    """
    Check for missing values in dataset
    """
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df)) * 100
    
    print(f"\n📊 Missing Values in {dataset_name}:")
    print("-" * 60)
    
    if missing.sum() == 0:
        print("✅ No missing values")
    else:
        for col, count in missing[missing > 0].items():
            pct = missing_pct[col]
            print(f"  {col}: {count} ({pct:.2f}%)")
    
    return missing[missing > 0]


def check_duplicates(df, dataset_name, key_cols=None):
    """
    Check for duplicate rows
    """
    print(f"\n🔍 Duplicates in {dataset_name}:")
    print("-" * 60)
    
    all_dups = df.duplicated(keep=False).sum()
    print(f"  Total duplicate rows: {all_dups}")
    
    if key_cols:
        key_dups = df.duplicated(subset=key_cols, keep=False).sum()
        print(f"  Duplicates on key columns {key_cols}: {key_dups}")
    
    return all_dups


def check_data_types(df, dataset_name):
    """
    Check for data type issues
    """
    print(f"\n📝 Data Types in {dataset_name}:")
    print("-" * 60)
    print(df.dtypes)


def validate_aum(df, aum_col="aum"):
    """
    Validate AUM values (should be non-negative)
    """
    print(f"\n💰 AUM Validation:")
    print("-" * 60)
    
    if aum_col not in df.columns:
        print(f"  ⚠️  Column '{aum_col}' not found")
        return
    
    negative_aum = (df[aum_col] < 0).sum()
    if negative_aum > 0:
        print(f"  ❌ Found {negative_aum} negative AUM values")
        print(f"     Min AUM: {df[aum_col].min()}")
        print(f"     Max AUM: {df[aum_col].max()}")
    else:
        print(f"  ✅ All AUM values are non-negative")


def validate_nav(df, nav_col="nav"):
    """
    Validate NAV values (should be positive)
    """
    print(f"\n📈 NAV Validation:")
    print("-" * 60)
    
    if nav_col not in df.columns:
        print(f"  ⚠️  Column '{nav_col}' not found")
        return
    
    invalid_nav = (df[nav_col] <= 0).sum()
    if invalid_nav > 0:
        print(f"  ❌ Found {invalid_nav} invalid NAV values (<=0)")
    else:
        print(f"  ✅ All NAV values are positive")
    
    print(f"     NAV Range: {df[nav_col].min():.2f} to {df[nav_col].max():.2f}")


def validate_amfi_codes(fund_master_df, nav_df, 
                       master_code_col="scheme_code", 
                       nav_code_col="scheme_code"):
    """
    Cross-validate AMFI codes between master and NAV datasets
    """
    print(f"\n🔗 AMFI Code Validation:")
    print("-" * 60)
    
    if master_code_col not in fund_master_df.columns:
        print(f"  ⚠️  Column '{master_code_col}' not found in fund_master")
        return
    
    if nav_code_col not in nav_df.columns:
        print(f"  ⚠️  Column '{nav_code_col}' not found in nav_history")
        return
    
    master_codes = set(fund_master_df[master_code_col].dropna())
    nav_codes = set(nav_df[nav_code_col].dropna())
    
    print(f"  Fund Master codes: {len(master_codes)}")
    print(f"  NAV History codes: {len(nav_codes)}")
    
    missing_in_nav = master_codes - nav_codes
    extra_in_nav = nav_codes - master_codes
    
    if missing_in_nav:
        print(f"\n  ❌ Missing in NAV History ({len(missing_in_nav)} codes):")
        for code in sorted(missing_in_nav)[:5]:
            fund_name = fund_master_df[fund_master_df[master_code_col] == code].iloc[0]['fund_name'] if 'fund_name' in fund_master_df.columns else 'Unknown'
            print(f"     Code {code}: {fund_name}")
        if len(missing_in_nav) > 5:
            print(f"     ... and {len(missing_in_nav) - 5} more")
    else:
        print(f"  ✅ All master codes have NAV data")
    
    if extra_in_nav:
        print(f"\n  ⚠️  Extra in NAV History ({len(extra_in_nav)} codes) - may be from other sources")
    else:
        print(f"  ✅ No extra codes in NAV history")


def validate_categories(df, category_col="category"):
    """
    Validate fund categories
    """
    print(f"\n🏷️  Category Validation:")
    print("-" * 60)
    
    if category_col not in df.columns:
        print(f"  ⚠️  Column '{category_col}' not found")
        return
    
    valid_categories = {"Equity", "Debt", "Hybrid", "Liquid", "Gold", "Other", "ELSS", "Money Market"}
    actual_categories = set(df[category_col].dropna().unique())
    
    invalid = actual_categories - valid_categories
    
    if invalid:
        print(f"  ⚠️  Invalid categories found: {invalid}")
    
    print(f"\n  Categories distribution:")
    for cat, count in df[category_col].value_counts().items():
        print(f"    {cat}: {count}")


def main():
    """
    Main validation function
    """
    print("\n" + "=" * 80)
    print("🔍 Data Validation & Exploration")
    print("=" * 80 + "\n")
    
    data_dir = Path("data/raw")
    
    if not data_dir.exists():
        print(f"❌ Data directory {data_dir} not found!")
        return
    
    # Look for fund_master and nav_history files
    master_file = None
    nav_file = None
    
    csv_files = list(data_dir.glob("*.csv"))
    
    for file in csv_files:
        if "master" in file.name.lower() or "fund" in file.name.lower():
            master_file = file
        elif "nav" in file.name.lower():
            nav_file = file
    
    if master_file:
        print(f"📂 Found Fund Master: {master_file.name}")
        fund_master = pd.read_csv(master_file)
        
        check_missing_values(fund_master, "Fund Master")
        check_duplicates(fund_master, "Fund Master", key_cols=["scheme_code"] if "scheme_code" in fund_master.columns else None)
        check_data_types(fund_master, "Fund Master")
        
        if "aum" in fund_master.columns:
            validate_aum(fund_master)
        
        if "category" in fund_master.columns:
            validate_categories(fund_master)
    else:
        print(f"⚠️  Fund Master file not found in {data_dir}")
    
    if nav_file:
        print(f"\n📂 Found NAV History: {nav_file.name}")
        nav_history = pd.read_csv(nav_file)
        
        check_missing_values(nav_history, "NAV History")
        check_duplicates(nav_history, "NAV History")
        check_data_types(nav_history, "NAV History")
        
        if "nav" in nav_history.columns:
            validate_nav(nav_history)
    else:
        print(f"\n⚠️  NAV History file not found in {data_dir}")
    
    # Cross-validation
    if master_file and nav_file:
        print(f"\n" + "=" * 80)
        print("🔗 Cross-Dataset Validation")
        print("=" * 80)
        validate_amfi_codes(fund_master, nav_history)
    
    print("\n" + "=" * 80)
    print("✅ Validation complete!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
