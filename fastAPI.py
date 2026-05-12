from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ServiceRequest(BaseModel):
    userId: str
    latitude: float
    longitude: float
    issueType: str

@app.post("/api/service-request")
async def create_service_request(request: ServiceRequest):
    return {
        "message": "Service request created",
        "data": request
    }