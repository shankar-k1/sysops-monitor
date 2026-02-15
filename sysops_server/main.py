from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles # Optional if we had local CSS/JS
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import datetime
import os

from . import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="SysOps Monitor")

# Templates
# Ensure path is correct relative to execution
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# HTML Routes
@app.get("/", include_in_schema=False)
def dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/server_view/{server_id}", include_in_schema=False)
def server_view(request: Request, server_id: int):
    return templates.TemplateResponse("server_detail.html", {"request": request, "server_id": server_id})

@app.get("/alerts_view", include_in_schema=False)
def alerts_view(request: Request):
    return templates.TemplateResponse("alerts.html", {"request": request})

# Pydantic Models
class ServerCreate(BaseModel):
    hostname: String
    ip_address: String

class MetricCreate(BaseModel):
    cpu_percent: float
    memory_percent: float
    disk_percent: float

class LogCreate(BaseModel):
    level: str
    message: str
    source_file: str

# API Endpoints

class HeartbeatRequest(BaseModel):
    hostname: str
    ip_address: str
    metrics: MetricCreate

# API Endpoints

@app.post("/heartbeat")
def heartbeat(
    data: HeartbeatRequest,
    db: Session = Depends(database.get_db)
):
    # Find or create server
    server = db.query(models.Server).filter(models.Server.hostname == data.hostname).first()
    if not server:
        server = models.Server(hostname=data.hostname, ip_address=data.ip_address)
        db.add(server)
        db.commit()
    
    # Update server status
    server.last_heartbeat = datetime.datetime.utcnow()
    server.status = "online"
    server.ip_address = data.ip_address # Update IP if changed
    
    # Add metrics
    new_metric = models.MetricPoint(
        server_id=server.id,
        cpu_percent=data.metrics.cpu_percent,
        memory_percent=data.metrics.memory_percent,
        disk_percent=data.metrics.disk_percent
    )
    db.add(new_metric)
    db.commit()
    
    # Check for alerts (Simple threshold)
    if data.metrics.cpu_percent > 90:
        alert = models.Alert(server_id=server.id, message=f"High CPU Usage: {data.metrics.cpu_percent}%")
        db.add(alert)
    if data.metrics.disk_percent > 90:
        alert = models.Alert(server_id=server.id, message=f"High Disk Usage: {data.metrics.disk_percent}%")
        db.add(alert)
        
    db.commit()
    return {"status": "ok"}

@app.post("/log/{hostname}")
def report_log(hostname: str, log: LogCreate, db: Session = Depends(database.get_db)):
    server = db.query(models.Server).filter(models.Server.hostname == hostname).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
        
    new_log = models.LogEvent(
        server_id=server.id,
        level=log.level,
        message=log.message,
        source_file=log.source_file
    )
    db.add(new_log)
    
    # Create Alert for Error/Exception
    alert_msg = f"Log {log.level}: {log.message[:50]}..."
    alert = models.Alert(server_id=server.id, message=alert_msg)
    db.add(alert)
    
    db.commit()
    return {"status": "logged"}

@app.get("/servers")
def get_servers(db: Session = Depends(database.get_db)):
    return db.query(models.Server).all()

@app.get("/server/{server_id}")
def get_server_details(server_id: int, db: Session = Depends(database.get_db)):
    server = db.query(models.Server).filter(models.Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    # Get last 50 metrics
    metrics = db.query(models.MetricPoint).filter(models.MetricPoint.server_id == server_id).order_by(models.MetricPoint.timestamp.desc()).limit(50).all()
    
    # Get recent logs
    logs = db.query(models.LogEvent).filter(models.LogEvent.server_id == server_id).order_by(models.LogEvent.timestamp.desc()).limit(20).all()
    
    return {
        "server": server,
        "metrics": metrics,
        "logs": logs
    }

@app.get("/alerts")
def get_alerts(db: Session = Depends(database.get_db)):
    return db.query(models.Alert).filter(models.Alert.resolved == False).order_by(models.Alert.timestamp.desc()).limit(50).all()

