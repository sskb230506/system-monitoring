from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from database import Base

class SystemMetrics(Base):
    __tablename__ = "system_metrics"

    id = Column(Integer, primary_key=True, index=True)
    host_id = Column(String, index=True)
    cpu_usage = Column(Float)
    memory_usage = Column(Float)
    disk_usage = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
