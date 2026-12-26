from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

EXPORTS_DIR = Path(__file__).resolve().parent.parent / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


def generate_dispatch_slip(appointment, worker, service_request, customer) -> str:
    """Generates a standardized PDF Job Dispatch Slip using ReportLab."""
    filename = f"dispatch_slip_{appointment.appointment_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf_path = EXPORTS_DIR / filename

    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, height - 60, "FIXLY — JOB DISPATCH SLIP")
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 80, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    c.line(50, height - 90, width - 50, height - 90)

    y = height - 125
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Appointment Details")
    c.setFont("Helvetica", 11)
    y -= 22
    c.drawString(60, y, f"Appointment ID: #{appointment.appointment_id}")
    y -= 18
    c.drawString(60, y, f"Scheduled Date: {appointment.scheduled_date}")
    y -= 18
    c.drawString(60, y, f"Service Fee: NPR {appointment.service_fee:.2f}")
    y -= 18
    c.drawString(60, y, f"Status: {appointment.completion_status}")

    y -= 35
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Assigned Worker")
    c.setFont("Helvetica", 11)
    y -= 22
    c.drawString(60, y, f"Name: {worker.full_name} (ID: #{worker.worker_id})")
    y -= 18
    c.drawString(60, y, f"Trade: {worker.trade_category} | Phone: {worker.phone}")

    y -= 35
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Customer & Service Request")
    c.setFont("Helvetica", 11)
    y -= 22
    c.drawString(60, y, f"Customer: {customer.full_name} | Phone: {customer.phone}")
    y -= 18
    c.drawString(60, y, f"Address: {customer.address}")
    y -= 18
    c.drawString(60, y, f"Priority: {service_request.priority}")
    y -= 18
    c.drawString(60, y, f"Issue: {service_request.issue_description[:85]}")

    y -= 60
    c.line(50, y, 220, y)
    c.line(width - 220, y, width - 50, y)
    c.setFont("Helvetica", 9)
    c.drawString(50, y - 14, "Agency Coordinator Signature")
    c.drawString(width - 220, y - 14, "Customer Signature")

    c.save()
    return str(pdf_path)
