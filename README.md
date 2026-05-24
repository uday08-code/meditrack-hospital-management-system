<<<<<<< HEAD
# Hospital Management System

A Flask-based hospital management system built to a 15-task specification (Parts 1–6): understanding & roles, project setup, database, authentication, admin (dashboard, departments, hospital & staff), staff features, and patient features.

## Quick Start

### 1. Virtual environment (Part 2 Task 3)

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Database (Part 2 Task 4)

- Create a MySQL database named `hospital_management` (or set `MYSQL_DATABASE` in `.env`).
- Copy `.env.example` to `.env` and set `MYSQL_USER`, `MYSQL_PASSWORD`, etc.
- Run in MySQL (in order):
  - `development/database/database_schema.sql` — creates all tables (drops existing; use on fresh DB).
  - `development/database/seed_data.sql` — optional sample data (replace password hashes with Werkzeug output).

### 4. Run the server (use the virtual environment)

Activate the virtual environment, then start the app:

```bash
source venv/bin/activate    # Linux/macOS
# Windows: venv\Scripts\activate

python run.py
```

Or in one line:

```bash
source venv/bin/activate && python run.py
```

Open http://127.0.0.1:5001 (or set `PORT` in `.env`) — you’ll be redirected to login. Register as Admin, Staff, or Patient and use the role-based menus.

## Task Mapping (15 tasks)

| Part | Task | Description | Status |
|------|------|-------------|--------|
| **1** | Task 1 | Understand Hospital Workflow (scope, roles, flow) | ✅ Docs / scope in README |
| **1** | Task 2 | Identify Roles & Responsibilities (admin, staff, patient; data access) | ✅ Enforced in routes & decorators |
| **2** | Task 3 | Flask Project Setup (venv, dependencies, structure, run server; validation, error messages) | ✅ `run.py`, `requirements.txt`, validation in forms |
| **2** | Task 4 | Database Setup (MySQL, connect Flask, create tables) | ✅ `config.py`, models, `development/database/database_schema.sql` |
| **3** | Task 5 | User Registration & Login (user table, forms, password hashing, session) | ✅ `auth_routes`, login/register templates |
| **3** | Task 6 | Navigation & Layout (navbar, role-based menu, footer, flash messages) | ✅ `base.html`, `navbar.html`, `footer.html` |
| **3** | Task 7 | Role Identification (store role, redirect by role, logout) | ✅ `decorators.py`, role in User |
| **4** | Task 8 | Admin Dashboard (home, view users, staff list, patient list) | ✅ `routes/admin_routes.py`; `admin/dashboard`, `admin/users`, `admin/staff_list`, `admin/patients` templates; admin blueprint registered; navbar links |
| **4** | Task 9 | Department (record, add/edit, view, list) | ✅ `admin/departments`, add/edit/view; department CRUD |
| **4** | Task 10 | Hospital & Staff Management (hospitals, add/edit staff with department, assign, activate/deactivate) | ✅ Hospital record (one only); staff add/edit with department; assign to hospital; activate/deactivate; staff list |
| **5** | Task 11 | Staff Dashboard (home, assigned hospital, patients, appointments) | ✅ Staff dashboard; view assigned hospital; patient list; appointments list |
| **5** | Task 12 | Patient Health Records (create, diagnosis, prescription, visit date, view previous) | ✅ Staff: create/view records; patient view own |
| **6** | Task 13 | Patient Dashboard (home, profile, hospital info, assigned doctor) | ✅ Dashboard; profile; hospital info; assigned doctor/staff |
| **6** | Task 14 | Appointment Booking (form; select department or doctor; datetime; status: Scheduled, Completed, NoShow, Cancelled; history) | ✅ Book by department or doctor; status options; history |
| **6** | Task 15 | Patient Appointments (appointment block, upcoming, filter by status, book new by department or doctor) | ✅ Dashboard upcoming; appointments page with status filter; book new |

## Project Structure

```
exskilence_project/
├── __init__.py           # App factory, blueprints, error handlers
├── app.py                # WSGI entry (optional)
├── config.py             # Config and MySQL URL
├── extensions.py         # db, login_manager
├── instance/             # Instance folder (uploads, etc.)
│   └── uploads/
├── models/               # User, Department, Hospital, Staff, Patient, Appointment, HealthRecord, RecordAttachment
├── routes/               # auth_routes, admin_routes (Task 8)
├── static/               # css/style.css, js/main.js
├── templates/            # base, navbar, footer; auth/; admin/ (dashboard, users, staff_list, patients); errors/
├── utils/                # decorators (admin_required, role_required), helpers
├── run.py                # or: python app.py / flask run
├── requirements.txt
├── .env.example
└── README.md
```

## Roles

- **Admin:** Dashboard, users, departments, hospitals, staff; department CRUD; hospital CRUD; add/edit staff (with department), assign to hospital, activate/deactivate; appointments list and status.
- **Staff:** Dashboard, appointments (update status: Scheduled, Completed, NoShow, Cancelled), assigned patients, health records (view/add/attachments for assigned patients).
- **Patient:** Dashboard (upcoming appointments, recent), profile, appointments (filter by status, book new by department or doctor), my health records (view, preview attachments).

Access is enforced with `@admin_required`, `@staff_required`, `@patient_required` from `utils.decorators`.

### Task 8 — Admin Dashboard (implemented)

- **Admin home** (`/admin/`): Dashboard with counts (users, staff, patients, hospitals) and quick links to list pages.
- **View all users** (`/admin/users`): Table of all system users (email, role, active, created).
- **View hospital staff list** (`/admin/staff`): Table of staff with name, email, designation, type, department, hospital, active, created.
- **View patient list** (`/admin/patients`): Table of patients with name, email, phone, DOB, address, created.

Admin routes are protected with `@login_required` and `@admin_required`. Navbar shows Dashboard, Users, Departments, Staff, Hospitals, Patients for admin role.

### Task 9 — Department (implemented)

- **Department list** (`/admin/departments`): All departments with add/edit/view links.
- **Add department** (`/admin/departments/add`): Create department (name, description).
- **View department** (`/admin/departments/<id>`): Department details and staff in that department.
- **Edit department** (`/admin/departments/<id>/edit`): Update name, description, active status.

### Task 10 — Hospital & Staff Management (implemented)

- **Hospital record (only one)** (`/admin/hospitals`): List hospitals; add allowed only if none exist.
- **Add/Edit hospital** (`/admin/hospitals/add`, `/admin/hospitals/<id>/edit`): Name, address, phone, active.
- **View hospital** (`/admin/hospitals/<id>`): Hospital details and staff assigned.
- **Add staff** (`/admin/staff/add`): Name, designation, staff type, department, hospital assignment, optional user link, active.
- **Edit staff** (`/admin/staff/<id>/edit`): Update department, assign to hospital, activate/deactivate.
- **View staff** (`/admin/staff/<id>`): Staff details with activate/deactivate toggle.
- **Staff list** (`/admin/staff`): Table with Add Staff, View, Edit, Activate/Deactivate actions.

### Task 11 — Staff Dashboard (implemented)

- **Staff home** (`/staff/`): Dashboard with assigned hospital, patient count, recent appointments, and quick links.
- **View assigned hospital** (`/staff/hospital`): Assigned hospital details (name, address, phone).
- **View patient list** (`/staff/patients`): Patients with appointments assigned to the logged-in staff member.
- **View appointments** (`/staff/appointments`): All appointments for the logged-in staff member.

Staff must have their user account linked to a Staff profile (via admin add/edit staff). Navbar shows Dashboard, Hospital, Patients, Appointments, Records for staff role.

### Task 12 — Patient Health Records (implemented)

- **Staff create record** (`/staff/records/add`): Create health record for assigned patients (visit date, diagnosis notes, prescription details, additional notes).
- **Staff view records** (`/staff/records`): Previous health records for staff's patients; view single record (`/staff/records/<id>`).
- **Patient view own records** (`/patient/records`): Patients view their own health records; view single record (`/patient/records/<id>`).

Staff can only create records for patients who have appointments with them. Patient blueprint registered; navbar shows My Records for patient role.

### Task 13 — Patient Dashboard (implemented)

- **Patient home** (`/patient/`): Dashboard with profile, hospital, assigned staff, health records count, and quick links.
- **View profile** (`/patient/profile`): Profile details (name, email, phone, date of birth, address).
- **View hospital** (`/patient/hospital`): Hospital information (name, address, phone).
- **View assigned doctor/staff** (`/patient/staff`): Staff/doctors the patient has appointments with.

Navbar shows Dashboard, Profile, Appointments, My Records for patient role.

### Task 14 — Appointment Booking (implemented)

- **Patient appointments** (`/patient/appointments`): List appointment history with status (Scheduled, Completed, No Show, Cancelled).
- **Book appointment** (`/patient/appointments/add`): Booking form with:
  - Filter by department (optional); select doctor/staff from department-filtered list.
  - Appointment date and time selection (datetime-local).
  - Notes (optional).
- **Staff appointments** (`/staff/appointments`): View all appointments linked to the staff; each row has a status dropdown to change status.
- **Staff update status** (`/staff/appointments/<id>/status`): POST endpoint; staff can change status of appointments linked to them (scheduled, completed, noshow, cancelled).

Status display uses `format_appointment_status` (e.g. noshow → "No Show"). Patient navbar: Appointments; Staff navbar: Appointments.

### Task 15 — Patient Appointments (implemented)

- **Patient home** (`/patient/`): Appointment block showing upcoming scheduled appointments (next 5); links to View All Upcoming, All Appointments, Book New.
- **Upcoming appointments** (`/patient/appointments?upcoming=1`): View future scheduled appointments.
- **Filter by status** (`/patient/appointments?status=scheduled` etc.): Filter by Scheduled, Completed, No Show, Cancelled.
- **Book new appointment** (`/patient/appointments/add`): Select department or doctor, choose date & time, notes. Accessible from dashboard, quick links, and appointments page.
=======
# meditrack-hospital-management-system
>>>>>>> 160100b09bf61ba88515fc91bc15ed5ff6bfcee4
