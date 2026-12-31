from app.db import Base
from sqlalchemy import Column, String, Float, UUID, Date, DateTime, Text, ForeignKey, text
import uuid
from datetime import datetime

class Project(Base):
    __tablename__ = "projects"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Expense(Base):
    __tablename__ = "expenses"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True)
    amount=Column(Float, nullable=False)
    name=Column(String, nullable=False)
    # Use a quoted empty string so SQLite CREATE TABLE contains DEFAULT ''
    description=Column(Text, nullable=False, server_default=text("''"))
    type=Column(String, nullable=False)
    date=Column(DateTime, default=datetime.utcnow)


class SanctionedAmount(Base):
    __tablename__ = "sanctioned_amounts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    sanction_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)