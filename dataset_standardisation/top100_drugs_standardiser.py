import numpy  as np
import pandas as pd
import os
import requests
import openpyxl
from datetime import date
from pathlib import Path

SOURCE_NAME = "drug_revenues"
SOURCE_DATE = date.today().strftime("%Y%m%d")
CLEAN_DATA_DIR = "data/cleaned"
Path(CLEAN_DATA_DIR).mkdir(parents=True, exist_ok=True)

CLEAN_FILE = f"{CLEAN_DATA_DIR}/{SOURCE_NAME}_cleaned_{SOURCE_DATE}.csv"

def extract():
    TOP100_FILE_PATH = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\Core Revenue Dataset\top100_drug_revenues_cleaned_indications.xlsx"
    df = pd.read_excel(TOP100_FILE_PATH)
    print("Extract complete.")

    return df

def clean_up(df):
       
    #remove drug names with brackets (e.g. Ketruda (US ONLY))
    mask = ~df["Drug"].str.contains(r"\(", na=False)
    df_total = df[mask]

    #drop unwanted columns
    columns_to_drop = [
    "Years since 1st US FDA approval",
    "US FDA Orphan indications (23-10-2020) (designations)"
    ]

    # Drop only if present (prevents KeyErrors)
    df_total = df_total.drop(columns=[c for c in columns_to_drop if c in df_total.columns])

    # Reshape the dataframe from wide to long format for revenue
    year_columns = [str(col) for col in df_total.columns if str(col).isdigit()]

    year_columns = [col for col in year_columns if col in df_total.columns]

    id_vars = [
        "Drug",
        "INN",
        "Date first registered by US FDA",
        "Company or Companies",
        "Indication",
        "Currency",
        "Cumulative revenue (in millions)"
    ]

    df_long = df_total.melt(
        id_vars=id_vars,
        value_vars=year_columns,
        var_name="year",
        value_name="revenue"
    )
    #convert revenue data types from string to numeric
    df_long["year"] = df_long["year"].astype(int)
    df_long["revenue"] = pd.to_numeric(df_long["revenue"], errors="coerce")

    #fill in the blanks
    #df_long["revenue"] = df_long["revenue"].fillna("")

    #save the file in cleaned data directory
    clean_out = Path(CLEAN_DATA_DIR) / "drugs_revenue_cleaned.csv"
    df_long.to_csv(clean_out, index=False)
    
    print("Clean up complete.")

    return df_long


df = extract()
df = clean_up(df)
print("All complete.")