from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class User(Base):
    __tablename__ = "tracking_users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    password = Column(String)

class Technician(Base):
    __tablename__ = "technicians"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    rating = Column(Float)
    vehicle = Column(String)
    lat = Column(Float)
    lng = Column(Float)

class ServiceRequest(Base):

    __tablename__ = "service_requests"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        String
    )

    issue_type = Column(
        String
    )

    user_lat = Column(
        Float
    )

    user_lng = Column(
        Float
    )

    status = Column(
        String,
        default="REQUESTED"
    )

    technician_id = Column(
        Integer,
        ForeignKey("technicians.id"),
        nullable=True
    )

    eta = Column(
        Integer
    )