from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from database import engine, SessionLocal
from models import Base, SystemMetrics

import sqlite3

conn = sqlite3.connect("metrics.db")
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM system_metrics")
print(cursor.fetchone())

app = FastAPI(title="System Monitoring Backend")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/ingest")
def ingest_metrics(payload: dict, db: Session = Depends(get_db)):
    print("Received payload:", payload)
    metrics = SystemMetrics(
        host_id=payload["host_id"],
        cpu_usage=payload["cpu"]["usage_percent"],
        memory_usage=payload["memory"]["percent"],
        disk_usage=payload["disk"]["percent"],
        timestamp=datetime.fromisoformat(payload["timestamp"])
    )

    db.add(metrics)
    db.commit()
    return {"status": "success"}
