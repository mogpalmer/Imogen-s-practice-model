import os
import requests
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date

from config.settings import DB_URI, RAW_DATA_DIR, CLEAN_DATA_DIR
from db.models import Base, Asset
from pathlib import Path

Path(RAW_DATA_DIR).mkdir(parents=True, exist_ok=True)
Path(CLEAN_DATA_DIR).mkdir(parents=True, exist_ok=True)

SOURCE_NAME = "clinicaltrials_gov"
SOURCE_DATE = date.today()
RAW_FILE = f"{RAW_DATA_DIR}/{SOURCE_NAME}_{SOURCE_DATE}.csv"
CLEAN_FILE = f"{CLEAN_DATA_DIR}/{SOURCE_NAME}_cleaned_{SOURCE_DATE}.csv"

def extract():
    url = "https://example-api.org/data"
    response = requests.get(url)
    response.raise_for_status()

    with open(RAW_FILE, "wb") as f:
        f.write(response.content)

def transform():
    df = pd.read_csv(RAW_FILE)

    df = df.rename(columns={
        "drug_name": "asset_name",
        "sponsor": "company",
        "condition": "indication",
        "first_approval": "launch_date"
    })

    df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce").dt.date
    df["valid_from"] = SOURCE_DATE
    df["valid_to"] = None
    df["source"] = SOURCE_NAME

    df = df.drop_duplicates(
        subset=["asset_name", "company", "indication"]
    )

    df.to_csv(CLEAN_FILE, index=False)
    return df

def load(df):
    engine = create_engine(DB_URI)
    Session = sessionmaker(bind=engine)
    session = Session()

    Base.metadata.create_all(engine)

    for _, row in df.iterrows():
        asset = Asset(
            asset_name=row["asset_name"],
            company=row["company"],
            indication=row["indication"],
            launch_date=row["launch_date"],
            source=row["source"],
            valid_from=row["valid_from"],
            valid_to=row["valid_to"]
        )
        session.merge(asset)

    session.commit()
    session.close()

def main():
    extract()
    df = transform()
    load(df)

if __name__ == "__main__":
    main()
