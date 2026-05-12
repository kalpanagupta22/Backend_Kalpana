from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import schemas
from websocket_manager import manager
import math



models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# Dummy Technician Assignment
# -----------------------------
def assign_technician(db):
    technician = db.query(models.Technician).first()

    if not technician:
        technician = models.Technician(
            name="Rahul Kumar",
            phone="9876543210",
            rating=4.8,
            vehicle="Bike",
            lat=28.6139,
            lng=77.2090
        )

        db.add(technician)
        db.commit()
        db.refresh(technician)

    return technician


# -----------------------------
# Calculate ETA
# -----------------------------
def calculate_eta(user_lat, user_lng, tech_lat, tech_lng):

    distance = math.sqrt(
        (user_lat - tech_lat) ** 2 +
        (user_lng - tech_lng) ** 2
    )

    eta = int(distance * 100)

    return eta


# =====================================================
# 1. CREATE SERVICE REQUEST
# =====================================================
@app.post("/api/service-request")
def create_service_request(
    request: schemas.ServiceRequestCreate,
    db: Session = Depends(get_db)
):

    technician = assign_technician(db)

    eta = calculate_eta(
        request.latitude,
        request.longitude,
        technician.lat,
        technician.lng
    )

    service_request = models.ServiceRequest(
        user_id=request.userId,
        issue_type=request.issueType,
        user_lat=request.latitude,
        user_lng=request.longitude,
        technician_id=technician.id,
        status="ASSIGNED",
        eta=eta
    )

    db.add(service_request)
    db.commit()
    db.refresh(service_request)

    return {
        "dispatchId": service_request.id,
        "technician": {
            "id": technician.id,
            "name": technician.name,
            "phone": technician.phone,
            "rating": technician.rating,
            "vehicle": technician.vehicle
        },
        "ETA": eta
    }


# =====================================================
# 2. GET TECHNICIAN DETAILS
# =====================================================
@app.get("/api/technician/{id}")
def get_technician(id: int, db: Session = Depends(get_db)):

    technician = db.query(models.Technician).filter(
        models.Technician.id == id
    ).first()

    if not technician:
        raise HTTPException(status_code=404, detail="Technician not found")

    return technician


# =====================================================
# 3. LIVE LOCATION TRACKING
# =====================================================
@app.websocket("/ws/tracking")
async def websocket_tracking(websocket: WebSocket):

    await manager.connect(websocket)

    try:
        while True:
            data = await websocket.receive_json()

            await manager.broadcast({
                "type": "locationUpdate",
                "technician_id": data["technician_id"],
                "latitude": data["latitude"],
                "longitude": data["longitude"],
                "speed": data["speed"]
            })

    except WebSocketDisconnect:
        manager.disconnect(websocket)


# =====================================================
# 4. ETA API
# =====================================================
@app.get("/api/eta/{dispatch_id}")
def get_eta(dispatch_id: int, db: Session = Depends(get_db)):

    request = db.query(models.ServiceRequest).filter(
        models.ServiceRequest.id == dispatch_id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    return {
        "dispatchId": request.id,
        "estimatedTime": request.eta
    }


# =====================================================
# 5. CHAT SYSTEM
# =====================================================
chat_messages = []

@app.post("/api/chat/send")
def send_message(message: dict):

    chat_messages.append(message)

    return {
        "message": "Message sent"
    }


@app.get("/api/chat/{dispatch_id}")
def get_messages(dispatch_id: int):

    messages = [
        msg for msg in chat_messages
        if msg["dispatchId"] == dispatch_id
    ]

    return messages


# =====================================================
# 6. UPDATE SERVICE STATUS
# =====================================================
@app.patch("/api/service-request/{id}")
def update_status(
    id: int,
    status_data: dict,
    db: Session = Depends(get_db)
):

    request = db.query(models.ServiceRequest).filter(
        models.ServiceRequest.id == id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    request.status = status_data["status"]

    db.commit()

    return {
        "message": "Status updated",
        "status": request.status
    }


# =====================================================
# 7. CANCEL REQUEST
# =====================================================
@app.post("/api/service-request/{id}/cancel")
def cancel_request(id: int, db: Session = Depends(get_db)):

    request = db.query(models.ServiceRequest).filter(
        models.ServiceRequest.id == id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    request.status = "CANCELLED"

    db.commit()

    return {
        "message": "Request cancelled"
    }


# =====================================================
# 8. NOTIFICATION API (Placeholder)
# =====================================================
@app.post("/api/notify")
def send_notification(data: dict):

    return {
        "message": "Push notification sent",
        "data": data
    }