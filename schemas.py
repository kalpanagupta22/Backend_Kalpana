from pydantic import BaseModel

class ServiceRequestCreate(BaseModel):
    userId: str
    latitude: float
    longitude: float
    issueType: str


class TechnicianResponse(BaseModel):
    id: int
    name: str
    phone: str
    rating: float
    vehicle: str


class LocationUpdate(BaseModel):
    technician_id: int
    latitude: float
    longitude: float
    speed: float