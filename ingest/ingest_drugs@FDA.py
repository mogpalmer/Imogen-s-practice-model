import os
import requests
import pandas as pd
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
from pathlib import Path

from config.settings import DB_URI, RAW_DATA_DIR, CLEAN_DATA_DIR
from db.models import Base, Asset

Path(RAW_DATA_DIR).mkdir(parents=True, exist_ok=True)
Path(CLEAN_DATA_DIR).mkdir(parents=True, exist_ok=True)

SOURCE_NAME = "drugs_fda"
SOURCE_DATE = date.today().strftime("%Y%m%d")

FDA_FILE_PATH = (
    r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\drugs@fda_07_01_26_products.xlsx"
)
RAW_FILE = f"{RAW_DATA_DIR}/{SOURCE_NAME}_{SOURCE_DATE}.csv"
CLEAN_FILE = f"{CLEAN_DATA_DIR}/{SOURCE_NAME}_cleaned_{SOURCE_DATE}.csv"

def extract():
    df = pd.read_excel(FDA_FILE_PATH)

    # Save untouched copy for traceability
    raw_out = Path(RAW_DATA_DIR) / "drugs_fda_raw.xlsx"
    df.to_excel(raw_out, index=False)
    print("Extract complete.")

    return df

COLUMN_MAP = {
    "Ingredient": "ingredient",
    "Trade_Name": "brand_name",
    "Applicant": "company_short",
    "Applicant_Full_Name": "company",
    "DF;Route": "dosage_form_route",
    "Strength": "strength",
    "Appl_Type": "application_type",
    "Appl_No": "application_number",
    "Approval_Date": "approval_date",
}

def transform(df):
    df = df[list(COLUMN_MAP.keys())]

    df = df.rename(columns=COLUMN_MAP)

    df["approval_date"] = pd.to_datetime(
        df["approval_date"], errors="coerce"
    )

    # Normalisation
    df["brand_name"] = df["brand_name"].str.strip()
    df["company"] = df["company"].str.strip()
    df["ingredient"] = df["ingredient"].str.lower().str.strip()

    # Metadata
    df["source"] = SOURCE_NAME
    df["valid_from"] = pd.Timestamp.today().normalize()
    df["valid_to"] = pd.NaT

    # Drop obvious junk
    df = df.dropna(subset=["brand_name", "company"])

    # Save cleaned snapshot
    Path(CLEAN_DATA_DIR).mkdir(parents=True, exist_ok=True)
    clean_out = Path(CLEAN_DATA_DIR) / "drugs_fda_cleaned.csv"
    df.to_csv(clean_out, index=False)
    print("Transform complete.")

    return df

def load(df):
    engine = create_engine(DB_URI)
    Base.metadata.create_all(engine)
    session = session()

    for _, row in df.iterrows():
        asset = Asset(
            brand_name=row["brand_name"],
            ingredient=row["ingredient"],
            company=row["company"],
            dosage_form_route=row["dosage_form_route"],
            application_type=row["application_type"],
            approval_date=row["approval_date"],
            source=row["source"],
            valid_from=row["valid_from"],
            valid_to=row["valid_to"],
        )
        session.merge(asset)
    print("Load complete.")

    session.commit()
    session.close()

def main():
    df = extract()
    df = transform(df)
    load(df)
    print("Main complete.")

if __name__ == "__main__":
    main()
