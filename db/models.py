from sqlalchemy import (
    Column, Integer, String, Date, DateTime, ForeignKey, UniqueConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True)
    brand_name = Column(String)
    ingredient = Column(String)
    company = Column(String)
    dosage_form_route = Column(String)
    application_type = Column(String)
    approval_date = Column(Date)
    source = Column(String)
    valid_from = Column(Date)
    valid_to = Column(Date)

    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "brand_name", "company", "valid_from",
            name="uq_brand_library"
        ),
    )
