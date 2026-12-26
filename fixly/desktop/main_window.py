from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLineEdit,
    QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QFileDialog,
    QFormLayout, QMessageBox, QLabel
)
from shared.database import SessionLocal
from shared.models import Worker, Customer, ServiceRequest, Appointment
from desktop.image_utils import process_and_save_photo
from desktop.pdf_utils import generate_dispatch_slip

TRADES = ["Plumber", "Electrician", "Carpenter", "AC Technician", "Appliance Repair", "Painter"]


class MainWindow(QMainWindow):
    def __init__(self, operator):
        super().__init__()
        self.operator = operator
        self.selected_photo_path = None
        self.setWindowTitle(f"Fixly — Local Service Agency Manager ({operator.full_name})")
        self.resize(1100, 700)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.tabs.addTab(self._build_workers_tab(), "Workers")
        self.tabs.addTab(self._build_customers_tab(), "Customers")
        self.tabs.addTab(self._build_requests_tab(), "Service Requests")
        self.tabs.addTab(self._build_appointments_tab(), "Appointments & Print")

        self.refresh_all()

    # ---------------- WORKERS TAB ----------------
    def _build_workers_tab(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        form_box = QVBoxLayout()
        form = QFormLayout()
        self.w_name = QLineEdit()
        self.w_phone = QLineEdit()
        self.w_trade = QComboBox()
        self.w_trade.addItems(TRADES)
        self.w_exp = QSpinBox()
        self.w_exp.setRange(0, 60)
        self.w_addr = QLineEdit()
        self.w_photo_label = QLabel("No photo selected")

        photo_btn = QPushButton("Upload Photo (Pillow)")
        photo_btn.clicked.connect(self.pick_worker_photo)

        form.addRow("Full Name:", self.w_name)
        form.addRow("Phone:", self.w_phone)
        form.addRow("Trade:", self.w_trade)
        form.addRow("Experience (yrs):", self.w_exp)
        form.addRow("Address:", self.w_addr)
        form.addRow(photo_btn, self.w_photo_label)
        form_box.addLayout(form)

        add_btn = QPushButton("Register Worker")
        add_btn.clicked.connect(self.add_worker)
        form_box.addWidget(add_btn)
        form_box.addStretch()

        self.workers_table = QTableWidget(0, 6)
        self.workers_table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Trade", "Exp", "Status"])

        layout.addLayout(form_box, 1)
        layout.addWidget(self.workers_table, 2)
        return widget

    def pick_worker_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Worker Photo", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self.selected_photo_path = process_and_save_photo(path)
            self.w_photo_label.setText("Photo saved")

    def add_worker(self):
        if not self.w_name.text().strip() or not self.w_phone.text().strip():
            QMessageBox.warning(self, "Validation", "Name and phone are required.")
            return
        db = SessionLocal()
        try:
            w = Worker(
                full_name=self.w_name.text().strip(),
                phone=self.w_phone.text().strip(),
                trade_category=self.w_trade.currentText(),
                experience_yrs=self.w_exp.value(),
                address=self.w_addr.text().strip(),
                photo_path=self.selected_photo_path,
                availability_status="Available",
            )
            db.add(w)
            db.commit()
            self.w_name.clear()
            self.w_phone.clear()
            self.w_addr.clear()
            self.selected_photo_path = None
            self.w_photo_label.setText("No photo selected")
            self.refresh_all()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            db.close()

    # ---------------- CUSTOMERS TAB ----------------
    def _build_customers_tab(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        form_box = QVBoxLayout()
        form = QFormLayout()
        self.c_name = QLineEdit()
        self.c_phone = QLineEdit()
        self.c_addr = QLineEdit()
        self.c_email = QLineEdit()
        form.addRow("Full Name:", self.c_name)
        form.addRow("Phone:", self.c_phone)
        form.addRow("Address:", self.c_addr)
        form.addRow("Email:", self.c_email)
        form_box.addLayout(form)

        add_btn = QPushButton("Register Customer")
        add_btn.clicked.connect(self.add_customer)
        form_box.addWidget(add_btn)
        form_box.addStretch()

        self.customers_table = QTableWidget(0, 5)
        self.customers_table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Address", "Email"])

        layout.addLayout(form_box, 1)
        layout.addWidget(self.customers_table, 2)
        return widget

    def add_customer(self):
        if not self.c_name.text().strip() or not self.c_phone.text().strip():
            QMessageBox.warning(self, "Validation", "Name and phone are required.")
            return
        db = SessionLocal()
        try:
            c = Customer(
                full_name=self.c_name.text().strip(),
                phone=self.c_phone.text().strip(),
                address=self.c_addr.text().strip(),
                email=self.c_email.text().strip() or None,
            )
            db.add(c)
            db.commit()
            self.c_name.clear()
            self.c_phone.clear()
            self.c_addr.clear()
            self.c_email.clear()
            self.refresh_all()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            db.close()

    # ---------------- REQUESTS TAB ----------------
    def _build_requests_tab(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        form_box = QVBoxLayout()
        form = QFormLayout()
        self.r_customer = QComboBox()
        self.r_trade = QComboBox()
        self.r_trade.addItems(TRADES)
        self.r_priority = QComboBox()
        self.r_priority.addItems(["Normal", "Urgent", "Low"])
        self.r_issue = QTextEdit()
        self.r_issue.setMaximumHeight(90)
        form.addRow("Customer:", self.r_customer)
        form.addRow("Required Trade:", self.r_trade)
        form.addRow("Priority:", self.r_priority)
        form.addRow("Issue:", self.r_issue)
        form_box.addLayout(form)

        add_btn = QPushButton("Log Service Request")
        add_btn.clicked.connect(self.add_request)
        form_box.addWidget(add_btn)
        form_box.addStretch()

        self.requests_table = QTableWidget(0, 6)
        self.requests_table.setHorizontalHeaderLabels(["ID", "Customer ID", "Trade", "Priority", "Issue", "Status"])

        layout.addLayout(form_box, 1)
        layout.addWidget(self.requests_table, 2)
        return widget

    def add_request(self):
        if self.r_customer.count() == 0 or not self.r_issue.toPlainText().strip():
            QMessageBox.warning(self, "Validation", "Select a customer and describe the issue.")
            return
        customer_id = self.r_customer.currentData()
        db = SessionLocal()
        try:
            req = ServiceRequest(
                customer_id=customer_id,
                operator_id=self.operator.operator_id,
                required_trade=self.r_trade.currentText(),
                priority=self.r_priority.currentText(),
                issue_description=self.r_issue.toPlainText().strip(),
                status="Pending",
            )
            db.add(req)
            db.commit()
            self.r_issue.clear()
            self.refresh_all()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            db.close()

    # ---------------- APPOINTMENTS TAB ----------------
    def _build_appointments_tab(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        form_box = QVBoxLayout()
        form = QFormLayout()
        self.a_request = QComboBox()
        self.a_worker = QComboBox()
        self.a_date = QLineEdit()
        self.a_date.setPlaceholderText("e.g., 2026-12-25 10:00 AM")
        self.a_fee = QDoubleSpinBox()
        self.a_fee.setMaximum(100000)
        self.a_fee.setValue(500.0)
        form.addRow("Pending Request:", self.a_request)
        form.addRow("Available Worker:", self.a_worker)
        form.addRow("Scheduled Date:", self.a_date)
        form.addRow("Service Fee (NPR):", self.a_fee)
        form_box.addLayout(form)

        assign_btn = QPushButton("Assign Worker & Create PDF Slip")
        assign_btn.clicked.connect(self.create_appointment)
        form_box.addWidget(assign_btn)

        complete_btn = QPushButton("Mark Selected Completed")
        complete_btn.clicked.connect(self.complete_selected_appointment)
        form_box.addWidget(complete_btn)
        form_box.addStretch()

        self.appts_table = QTableWidget(0, 6)
        self.appts_table.setHorizontalHeaderLabels(["ID", "Req ID", "Worker ID", "Date", "Fee", "Status"])

        layout.addLayout(form_box, 1)
        layout.addWidget(self.appts_table, 2)
        return widget

    def create_appointment(self):
        if self.a_request.count() == 0 or self.a_worker.count() == 0:
            QMessageBox.warning(self, "Dispatch", "Need both a pending request and an available worker.")
            return
        req_id = self.a_request.currentData()
        worker_id = self.a_worker.currentData()
        db = SessionLocal()
        try:
            req = db.query(ServiceRequest).get(req_id)
            worker = db.query(Worker).get(worker_id)
            appt = Appointment(
                request_id=req_id,
                worker_id=worker_id,
                operator_id=self.operator.operator_id,
                scheduled_date=self.a_date.text().strip() or "TBD",
                service_fee=self.a_fee.value(),
                completion_status="Assigned",
            )
            req.status = "Assigned"
            worker.availability_status = "Assigned"
            db.add(appt)
            db.commit()
            db.refresh(appt)

            pdf_path = generate_dispatch_slip(appt, worker, req, req.customer)
            QMessageBox.information(self, "Dispatched", f"Appointment #{appt.appointment_id} created.\nPDF saved: {pdf_path}")
            self.refresh_all()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            db.close()

    def complete_selected_appointment(self):
        row = self.appts_table.currentRow()
        if row < 0:
            return
        appt_id = int(self.appts_table.item(row, 0).text())
        db = SessionLocal()
        try:
            appt = db.query(Appointment).get(appt_id)
            if appt:
                appt.completion_status = "Completed"
                if appt.worker:
                    appt.worker.availability_status = "Available"
                if appt.service_request:
                    appt.service_request.status = "Completed"
                db.commit()
                self.refresh_all()
        finally:
            db.close()

    # ---------------- REFRESH ALL ----------------
    def refresh_all(self):
        db = SessionLocal()
        try:
            workers = db.query(Worker).all()
            self.workers_table.setRowCount(len(workers))
            self.a_worker.clear()
            for i, w in enumerate(workers):
                for j, val in enumerate([w.worker_id, w.full_name, w.phone, w.trade_category, w.experience_yrs, w.availability_status]):
                    self.workers_table.setItem(i, j, QTableWidgetItem(str(val)))
                if w.availability_status == "Available":
                    self.a_worker.addItem(f"#{w.worker_id} {w.full_name} ({w.trade_category})", w.worker_id)

            customers = db.query(Customer).all()
            self.customers_table.setRowCount(len(customers))
            self.r_customer.clear()
            for i, c in enumerate(customers):
                for j, val in enumerate([c.customer_id, c.full_name, c.phone, c.address, c.email or ""]):
                    self.customers_table.setItem(i, j, QTableWidgetItem(str(val)))
                self.r_customer.addItem(f"#{c.customer_id} {c.full_name}", c.customer_id)

            reqs = db.query(ServiceRequest).all()
            self.requests_table.setRowCount(len(reqs))
            self.a_request.clear()
            for i, r in enumerate(reqs):
                for j, val in enumerate([r.request_id, r.customer_id, r.required_trade, r.priority, r.issue_description, r.status]):
                    self.requests_table.setItem(i, j, QTableWidgetItem(str(val)))
                if r.status == "Pending":
                    self.a_request.addItem(f"#{r.request_id} {r.required_trade} ({r.priority})", r.request_id)

            appts = db.query(Appointment).all()
            self.appts_table.setRowCount(len(appts))
            for i, a in enumerate(appts):
                for j, val in enumerate([a.appointment_id, a.request_id, a.worker_id, a.scheduled_date, a.service_fee, a.completion_status]):
                    self.appts_table.setItem(i, j, QTableWidgetItem(str(val)))
        finally:
            db.close()
