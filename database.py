from sqlalchemy import create_engine, Column, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///audits.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class AuditRecord(Base):
    __tablename__ = "audits"

    audit_id = Column(String, primary_key=True, index=True)
    timestamp = Column(String)
    report = Column(Text)
    reference = Column(Text)
    result = Column(Text)

Base.metadata.create_all(bind=engine)