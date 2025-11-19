from sqlalchemy.orm import Session
from . import models, schemas
import random
import datetime

def get_alarms(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Alarm).offset(skip).limit(limit).all()

def get_metrics(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Metric).offset(skip).limit(limit).all()

def get_devices(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Device).offset(skip).limit(limit).all()

def create_device(db: Session, device: schemas.DeviceCreate):
    db_device = models.Device(**device.dict())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def create_alarm(db: Session, alarm: schemas.AlarmCreate):
    db_alarm = models.Alarm(**alarm.dict())
    db.add(db_alarm)
    db.commit()
    db.refresh(db_alarm)
    return db_alarm

def create_metric(db: Session, metric: schemas.MetricCreate):
    db_metric = models.Metric(**metric.dict())
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return db_metric

def simulate_data(db: Session):
    # Clear existing data
    db.query(models.Alarm).delete()
    db.query(models.Metric).delete()
    db.query(models.Device).delete()
    db.commit()

    # Create devices
    devices = []
    for i in range(10):
        device_data = schemas.DeviceCreate(
            name=f"router-{i+1}",
            ip_address=f"192.168.1.{i+1}",
            status="online" if random.random() > 0.1 else "offline"
        )
        device = create_device(db, device_data)
        devices.append(device)

    # Create alarms
    severities = ["critical", "major", "minor", "warning"]
    for device in devices:
        if device.status == "online":
            for _ in range(random.randint(0, 3)):
                alarm_data = schemas.AlarmCreate(
                    device=device.name,
                    severity=random.choice(severities),
                    description=f"High CPU utilization on {device.name}"
                )
                create_alarm(db, alarm_data)

    # Create metrics
    metric_names = ["cpu_usage", "memory_usage", "latency"]
    for device in devices:
        if device.status == "online":
            for metric_name in metric_names:
                metric_data = schemas.MetricCreate(
                    device=device.name,
                    metric_name=metric_name,
                    value=random.uniform(10.0, 90.0)
                )
                create_metric(db, metric_data)
    
    return {"status": "Simulation complete"}
