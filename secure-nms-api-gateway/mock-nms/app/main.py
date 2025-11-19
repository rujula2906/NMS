import os
from fastapi import FastAPI, Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from . import crud, models, schemas
from .database import SessionLocal, engine, get_db
from typing import List, Optional
import requests

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mock NMS API",
    description="A mock Network Management System API for testing the secure gateway.",
    version="0.1.0",
)

AUTH_SERVER_INTROSPECT_URL = os.getenv(
    "AUTH_SERVER_INTROSPECT_URL", "http://auth-server:8000/introspect"
)


def verify_token(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
        )

    try:
        response = requests.post(
            AUTH_SERVER_INTROSPECT_URL,
            headers={"Authorization": authorization},
            timeout=5,
        )
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to reach auth server",
        ) from exc

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token introspection failed",
        )

    payload = response.json()
    if not payload.get("active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive token",
        )

    return payload

@app.on_event("startup")
def on_startup():
    # Create a single session to seed the database
    db = SessionLocal()
    # Check if there are any devices, if not, simulate data
    if db.query(models.Device).count() == 0:
        crud.simulate_data(db)
    db.close()

@app.get("/alarms", response_model=List[schemas.Alarm])
def read_alarms(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    token: dict = Depends(verify_token),
):
    alarms = crud.get_alarms(db, skip=skip, limit=limit)
    return alarms

@app.get("/metrics", response_model=List[schemas.Metric])
def read_metrics(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    token: dict = Depends(verify_token),
):
    metrics = crud.get_metrics(db, skip=skip, limit=limit)
    return metrics

@app.get("/devices", response_model=List[schemas.Device])
def read_devices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    token: dict = Depends(verify_token),
):
    devices = crud.get_devices(db, skip=skip, limit=limit)
    return devices

@app.post("/simulate", status_code=201)
def simulate_new_data(
    db: Session = Depends(get_db),
    token: dict = Depends(verify_token),
):
    result = crud.simulate_data(db)
    return result

@app.get("/health")
def health_check(token: dict = Depends(verify_token)):
    return {"status": "ok"}
