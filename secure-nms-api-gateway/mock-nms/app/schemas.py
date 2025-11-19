from pydantic import BaseModel
from typing import List, Optional
import datetime

class AlarmBase(BaseModel):
    device: str
    severity: str
    description: str

class AlarmCreate(AlarmBase):
    pass

class Alarm(AlarmBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        orm_mode = True

class MetricBase(BaseModel):
    device: str
    metric_name: str
    value: float

class MetricCreate(MetricBase):
    pass

class Metric(MetricBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        orm_mode = True

class DeviceBase(BaseModel):
    name: str
    ip_address: str
    status: str

class DeviceCreate(DeviceBase):
    pass

class Device(DeviceBase):
    id: int

    class Config:
        orm_mode = True
