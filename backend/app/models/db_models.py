from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, JSON, BigInteger

from app.core.database import Base


class ServerApplication(Base):
    __tablename__ = "server_application"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    applicant_name = Column(String(64), nullable=False)
    department = Column(String(128), nullable=False)
    contact_email = Column(String(128), nullable=False)
    contact_phone = Column(String(32), nullable=False)
    project_name = Column(String(128), nullable=False)
    project_description = Column(Text, nullable=False)
    data_level = Column(String(32), nullable=False)
    availability_requirement = Column(String(128), nullable=False)
    concurrency_estimate = Column(Integer, nullable=False)
    data_volume_estimate_gb = Column(Integer, nullable=False)
    external_network_needed = Column(Boolean, nullable=False)
    external_audience_desc = Column(String(255), nullable=True)
    database_type_preference = Column(String(64), nullable=True)
    generated_plan = Column(JSON, nullable=True)
    status = Column(String(32), nullable=False, default="DRAFT")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class OperationLog(Base):
    __tablename__ = "operation_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    operation_type = Column(String(32), nullable=False)
    entity_type = Column(String(64), nullable=False)
    entity_id = Column(BigInteger, nullable=False)
    operator = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

