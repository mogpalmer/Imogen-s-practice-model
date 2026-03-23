import numpy as np
import pandas as pd
import os
import requests
import openpyxl
from datetime import date
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from calc_datasets.currency_converter import load_exchange_rates, convert_to_usd

SOURCE_NAME = "drug_revenues"
SOURCE_DATE = date.today().strftime("%Y%m%d")
CLEAN_DATA_DIR = "data/cleaned"
Path(CLEAN_DATA_DIR).mkdir(parents=True, exist_ok=True)

CLEAN_FILE = f"{CLEAN_DATA_DIR}/{SOURCE_NAME}_cleaned_{SOURCE_DATE}.csv"

def extract():
    TOP100_FILE_PATH = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\Core Revenue Dataset\top100_drug_revenues_cleaned_indications.xlsx"
    df = pd.read_excel(TOP100_FILE_PATH)
    print("Extract complete.")
    print(f"Initial shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    return df

def clean_up(df):
    # Debugging: check initial data
    print(f"\nStarting cleanup with {len(df)} rows")
    
    # Remove drug names with brackets (e.g. Ketruda (US ONLY))
    mask = ~df["Drug"].str.contains(r"\(", na=False)
    df_total = df[mask]
    print(f"After removing drugs with brackets: {len(df_total)} rows")
    
    # Drop unwanted columns
    columns_to_drop = [
        "Years since 1st US FDA approval",
        "US FDA Orphan indications (23-10-2020) (designations)"
    ]
    
    df_total = df_total.drop(columns=[c for c in columns_to_drop if c in df_total.columns])
    
    # Identify year columns (should be between 1990-2025)
    year_columns = [col for col in df_total.columns 
                    if str(col).isdigit() and 1990 <= int(col) <= 2025]
    
    print(f"\nYear columns found: {year_columns}")
    
    # Check if there's data in year columns
    for year in year_columns[:3]:  # Check first 3 years as sample
        non_null = df_total[year].notna().sum()
        print(f"Year {year}: {non_null} non-null values")
    
    id_vars = [
        "Drug",
        "INN",
        "Date first registered by US FDA",
        "Company or Companies",
        "Indication",
        "Currency",
        "Cumulative revenue (in millions)"
    ]
    
    # Only use id_vars that exist in the dataframe
    id_vars = [col for col in id_vars if col in df_total.columns]
    print(f"\nID variables used: {id_vars}")
    
    # Reshape from wide to long format
    df_long = df_total.melt(
        id_vars=id_vars,
        value_vars=year_columns,
        var_name="year",
        value_name="revenue"
    )
    
    # Convert data types
    df_long["year"] = df_long["year"].astype(int)
    df_long["revenue"] = pd.to_numeric(df_long["revenue"], errors="coerce")
    
    print(f"\nAfter melting: {len(df_long)} rows")
    print(f"Non-null revenue values: {df_long['revenue'].notna().sum()}")
    print(f"Null revenue values: {df_long['revenue'].isna().sum()}")
    
    # DON'T drop rows with missing revenue - keep them as blanks
    # This was your issue - you want to keep the structure even with missing data
    
    # Save the file
    clean_out = Path(CLEAN_DATA_DIR) / f"drugs_revenue_prepared_usd_{SOURCE_DATE}.csv"
    df_long.to_csv(clean_out, index=False)
    
    print(f"\nClean up complete. Saved {len(df_long)} rows to {clean_out}")
    print(f"\nFirst few rows:\n{df_long.head(10)}")
    
    return df_long


df = extract()
df_long = clean_up(df)

exchange_rate_file_path = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\Calculation datasets\USD_EUR_CHF_DKK_JPY_GBP exchange rates.xlsx"

load_exchange_rates(exchange_rate_file_path)
df_merged = convert_to_usd(df_long, exchange_rate_file_path)

final_dataset = Path(CLEAN_DATA_DIR) / f"drugs_revenue_prepped_cleaned_usd_{SOURCE_DATE}.csv"
df_merged.to_csv(final_dataset, index=False)

print("\nAll complete.")
print("\nSaved result to: ")