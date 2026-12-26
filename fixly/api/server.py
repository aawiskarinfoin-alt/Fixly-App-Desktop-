from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from shared.database import SessionLocal, init_db
from shared.models import Customer, Worker, ServiceRequest, Appointment

init_db()
app = FastAPI(title="Fixly API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class CustomerRegister(BaseModel):
    full_name: str
    phone: str
    address: str
    email: str | None = None


class RequestCreate(BaseModel):
    customer_id: int
    required_trade: str
    issue_description: str
    priority: str = "Normal"


class StatusUpdate(BaseModel):
    completion_status: str


@app.get("/")
def root():
    return {"service": "Fixly API", "status": "running"}


@app.post("/customers/register")
def register_customer(payload: CustomerRegister, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.phone == payload.phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    customer = Customer(**payload.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return {
        "customer_id": customer.customer_id,
        "full_name": customer.full_name,
        "phone": customer.phone,
    }


@app.get("/workers")
def list_workers(trade: str | None = None, available_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(Worker)
    if trade:
        query = query.filter(Worker.trade_category == trade)
    if available_only:
        query = query.filter(Worker.availability_status == "Available")
    workers = query.all()
    return [
        {
            "worker_id": w.worker_id,
            "full_name": w.full_name,
            "phone": w.phone,
            "trade_category": w.trade_category,
            "experience_yrs": w.experience_yrs,
            "availability_status": w.availability_status,
        }
        for w in workers
    ]


@app.post("/requests")
def create_service_request(payload: RequestCreate, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == payload.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    req = ServiceRequest(**payload.model_dump(), status="Pending")
    db.add(req)
    db.commit()
    db.refresh(req)
    return {"request_id": req.request_id, "status": req.status}


@app.get("/customers/{customer_id}/requests")
def customer_requests(customer_id: int, db: Session = Depends(get_db)):
    reqs = db.query(ServiceRequest).filter(ServiceRequest.customer_id == customer_id).all()
    return [
        {
            "request_id": r.request_id,
            "required_trade": r.required_trade,
            "issue_description": r.issue_description,
            "priority": r.priority,
            "status": r.status,
            "request_date": r.request_date.isoformat() if r.request_date else None,
        }
        for r in reqs
    ]


@app.get("/workers/{worker_id}/appointments")
def worker_appointments(worker_id: int, db: Session = Depends(get_db)):
    appts = db.query(Appointment).filter(Appointment.worker_id == worker_id).all()
    return [
        {
            "appointment_id": a.appointment_id,
            "request_id": a.request_id,
            "scheduled_date": a.scheduled_date,
            "service_fee": a.service_fee,
            "completion_status": a.completion_status,
            "issue_description": a.service_request.issue_description if a.service_request else "",
            "customer_name": a.service_request.customer.full_name if a.service_request and a.service_request.customer else "",
            "customer_address": a.service_request.customer.address if a.service_request and a.service_request.customer else "",
        }
        for a in appts
    ]


@app.patch("/appointments/{appointment_id}/status")
def update_appointment_status(appointment_id: int, payload: StatusUpdate, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.appointment_id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appt.completion_status = payload.completion_status
    if payload.completion_status in ("Completed", "Cancelled"):
        if appt.worker:
            appt.worker.availability_status = "Available"
        if appt.service_request:
            appt.service_request.status = payload.completion_status
    db.commit()
    return {"appointment_id": appt.appointment_id, "completion_status": appt.completion_status}
