from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from .database import Base


class Operator(Base):
    __tablename__ = "operators"

    operator_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=False)
    role = Column(String(30), default="coordinator", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Worker(Base):
    __tablename__ = "workers"

    worker_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    trade_category = Column(String(50), nullable=False, index=True)
    experience_yrs = Column(Integer, default=0)
    address = Column(String(255), nullable=False)
    photo_path = Column(String(255), nullable=True)
    availability_status = Column(String(30), default="Available", index=True)

    appointments = relationship("Appointment", back_populates="worker")


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    address = Column(String(255), nullable=False)
    email = Column(String(120), nullable=True)
    registered_at = Column(DateTime, default=datetime.utcnow)

    requests = relationship("ServiceRequest", back_populates="customer")


class ServiceRequest(Base):
    __tablename__ = "service_requests"

    request_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.operator_id"), nullable=True)
    required_trade = Column(String(50), nullable=False, index=True)
    issue_description = Column(Text, nullable=False)
    priority = Column(String(20), default="Normal")
    request_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(30), default="Pending", index=True)

    customer = relationship("Customer", back_populates="requests")
    appointments = relationship("Appointment", back_populates="service_request")


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("service_requests.request_id"), nullable=False)
    worker_id = Column(Integer, ForeignKey("workers.worker_id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.operator_id"), nullable=True)
    appointed_at = Column(DateTime, default=datetime.utcnow)
    scheduled_date = Column(String(40), nullable=False)
    service_fee = Column(Float, default=0.0)
    completion_status = Column(String(30), default="Assigned")

    service_request = relationship("ServiceRequest", back_populates="appointments")
    worker = relationship("Worker", back_populates="appointments")
