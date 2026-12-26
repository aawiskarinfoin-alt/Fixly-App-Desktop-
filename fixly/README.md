# Fixly — Local Service Agency Desktop Platform & API

Built according to the Fixly Project Proposal (PySide6 + QDarkStyle + SQLAlchemy + SQLite + bcrypt + Pillow + ReportLab/QPrinter + FastAPI for Android integration).

## 1. Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

## 2. Run the Desktop App (Agency Workstation)

```bash
python -m desktop.main
```

**Default Operator Login:**
- Username: `admin`
- Password: `admin123`

(You can create additional operators inside the database or via `shared/security.py`.)

## 3. Run the FastAPI Server (For Android Customer & Worker Apps)

```bash
uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API docs will be available at:
`http://localhost:8000/docs`

Your Android app on the same Wi-Fi network can connect to:
`http://<YOUR_PC_LOCAL_IP>:8000`

### Key Endpoints for Android
- `POST /customers/register` — Register a new customer
- `GET /workers?trade=Plumber` — List workers (optionally filtered by trade)
- `POST /requests` — Submit a new service request
- `GET /customers/{customer_id}/requests` — View customer's requests
- `GET /workers/{worker_id}/appointments` — View worker's assigned jobs
- `PATCH /appointments/{appointment_id}/status` — Update appointment status (Completed / Cancelled)
