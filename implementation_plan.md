# Campus Medical Report System — Implementation Plan

## Overview

A full-stack web application for managing campus medical reports at Eastern University, Sri Lanka — Trincomalee Campus. Three user roles (Student, Campus Doctor, HOD) interact through a multi-step approval workflow with notifications.

**Tech Stack:** Flask (Python) · MongoDB · HTML/CSS/JS  
**Branding:** EUSL Trincomalee Campus colors (deep red `#920F0F`, gold `#FFB56D`, dark navy `#1a1a2e`)

---

## User Review Required

> [!IMPORTANT]
> **MongoDB Connection** — The plan uses `mongodb://localhost:27017/campus_medical` by default. Confirm if you have MongoDB installed locally or want to use MongoDB Atlas (cloud). The connection string will go in `.env`.

> [!IMPORTANT]
> **File Storage** — Medical documents (PDF/Image) will be stored locally in `uploads/` folder on the server. File paths saved in MongoDB. Confirm if cloud storage (e.g., Cloudinary) is preferred instead.

> [!IMPORTANT]
> **University Assets** — The EUSL official logo and faculty images (FAS, FCBS, Siddha) are not freely downloadable. I will generate placeholder logo/images using AI image generation. You can replace them with official assets later.

---

## Open Questions

> [!NOTE]
> **Notification system** — The plan implements in-app notifications (stored in MongoDB, shown on each user's dashboard). No email/SMS. Is that acceptable?

> [!NOTE]
> **HOD scope** — Each HOD sees only reports from their own department. Confirmed?

---

## Project Structure

```
final project/
├── app.py                     # Main Flask application
├── .env                       # Environment variables (credentials, secrets)
├── requirements.txt           # Python dependencies
├── config.py                  # Configuration loader
├── uploads/                   # Uploaded medical documents
├── static/
│   ├── css/
│   │   └── style.css          # Global styles + EUSL branding
│   ├── js/
│   │   └── main.js            # Frontend logic (forms, AJAX, notifications)
│   ├── images/
│   │   ├── logo.png           # EUSL Trincomalee campus logo (generated)
│   │   ├── fas.png            # FAS faculty image
│   │   ├── fcbs.png           # FCBS faculty image
│   │   └── siddha.png         # Siddha faculty image
│   └── uploads/               # (symlink or alias to uploads/)
├── templates/
│   ├── base.html              # Base template with sidebar, nav, notifications
│   ├── login.html             # Unified login page (all roles)
│   ├── register.html          # Student registration page
│   ├── student/
│   │   ├── dashboard.html     # Student dashboard
│   │   └── submit_report.html # Medical report submission form
│   ├── doctor/
│   │   └── dashboard.html     # Doctor dashboard with reports table
│   └── hod/
│       └── dashboard.html     # HOD dashboard with forwarded reports
├── routes/
│   ├── __init__.py
│   ├── auth.py                # Login, register, logout routes
│   ├── student.py             # Student routes
│   ├── doctor.py              # Doctor routes
│   ├── hod.py                 # HOD routes
│   └── notifications.py       # Notification API routes
└── utils/
    ├── __init__.py
    ├── db.py                  # MongoDB connection helper
    ├── auth_helpers.py        # Password hashing, validation, session checks
    └── validators.py          # Date validation, file validation
```

---

## Proposed Changes

### 1. Environment & Configuration

#### [NEW] `.env`
- `SECRET_KEY` — Flask session secret
- `MONGO_URI` — MongoDB connection string
- `DOCTOR_CREDENTIALS` — JSON with doctor username/password
- `HOD_CREDENTIALS` — JSON with all 5 HOD credentials
- `UPLOAD_FOLDER` — Path for uploaded files

#### [NEW] `config.py`
- Load `.env` using `python-dotenv`
- Parse `DOCTOR_CREDENTIALS` and `HOD_CREDENTIALS` from env
- Expose config constants

#### [NEW] `requirements.txt`
```
Flask==3.1.1
pymongo==4.12.0
python-dotenv==1.1.0
werkzeug==3.1.3
```

---

### 2. Database Layer

#### [NEW] `utils/db.py`
- `get_db()` — Returns MongoDB database instance
- Collections: `users`, `reports`, `notifications`, `pending_registrations`

#### MongoDB Collections Schema:

**`users`** (approved students only)
```json
{
  "_id": "ObjectId",
  "username": "2021COM66",
  "password": "<hashed>",
  "full_name": "John Doe",
  "reg_number": "EUSL/TC/IS/2021/COM/66",
  "index_number": "21COM517",
  "study_year": "2021/2022",
  "faculty": "FAS",
  "department": "Computer Science",
  "role": "student",
  "created_at": "datetime"
}
```

**`pending_registrations`** (awaiting HOD approval)
```json
{
  "_id": "ObjectId",
  "username": "2021COM66",
  "password": "<hashed>",
  "full_name": "John Doe",
  "reg_number": "EUSL/TC/IS/2021/COM/66",
  "index_number": "21COM517",
  "study_year": "2021/2022",
  "faculty": "FAS",
  "department": "Computer Science",
  "id_front": "uploads/id_front_xxx.jpg",
  "id_back": "uploads/id_back_xxx.jpg",
  "status": "pending",  // pending | approved | rejected
  "created_at": "datetime"
}
```

**`reports`**
```json
{
  "_id": "ObjectId",
  "student_username": "2021COM66",
  "student_name": "John Doe",
  "study_year": "2021/2022",
  "faculty": "FAS",
  "department": "Computer Science",
  "medical_file": "uploads/medical_xxx.pdf",
  "medical_given_date": "2026-04-28",
  "leave_from": "2026-04-28",
  "leave_to": "2026-05-02",
  "submitted_at": "datetime",
  "status": "pending",  // pending | doctor_approved | doctor_rejected | hod_approved | hod_rejected
  "doctor_action": {
    "action": "approved",
    "reason": null,
    "acted_at": "datetime"
  },
  "hod_action": {
    "action": null,
    "reason": null,
    "acted_at": null
  }
}
```

**`notifications`**
```json
{
  "_id": "ObjectId",
  "recipient": "2021COM66",  // username or "doctor" or "hod_cs"
  "message": "Your medical report has been approved by the doctor.",
  "report_id": "ObjectId",
  "is_read": false,
  "created_at": "datetime"
}
```

---

### 3. Authentication System

#### [NEW] `routes/auth.py`

**POST `/register`**
- Validate registration number format: `EUSL/TC/IS/YYYY/DEPT/NN`
- Validate password: min 8 chars, 1 uppercase, 1 special symbol
- Auto-generate username from reg number (e.g., `EUSL/TC/IS/2021/COM/66` → `2021COM66`)
- **Show the generated username live** to the student on the registration form as they type the registration number (e.g., "Your username will be: `2021COM66`")
- Accept ID front & back image uploads
- Hash password with `werkzeug.security.generate_password_hash`
- Save to `pending_registrations` with status `pending`
- Send notification to the appropriate HOD based on faculty+department

**POST `/login`**
- Single login page for all roles
- Check credentials against:
  1. Doctor credentials (from `.env`)
  2. HOD credentials (from `.env`) — iterate all 5
  3. Student credentials (from `users` collection)
- Set session with `role`, `username`, `faculty`, `department`
- Redirect to appropriate dashboard

**GET `/logout`**
- Clear session, redirect to login

#### [NEW] `utils/auth_helpers.py`
- `hash_password(pwd)` / `check_password(pwd, hashed)`
- `login_required(role)` — Decorator for route protection
- `validate_password(pwd)` — Check uppercase + special char requirement

---

### 4. Student Features

#### [NEW] `routes/student.py`

**GET `/student/dashboard`**
- Show student info card
- List all submitted reports with status badges
- Show notifications

**GET `/student/submit-report`**
- Form with auto-filled fields (name, faculty, department, year)
- File upload (PDF/Image, max 5MB)
- Date picker for medical given date, leave from, leave to
- Client-side + server-side date validation:
  - `leave_to` must be before current submission date
  - `(submission_date - medical_given_date) <= 14 days`
  - Show day count between from and to

**POST `/student/submit-report`**
- Validate dates, file type
- Save file to `uploads/`
- Create report document in MongoDB
- Notify doctor

---

### 5. Doctor Features

#### [NEW] `routes/doctor.py`

**GET `/doctor/dashboard`**
- Table of all submitted reports (status: `pending`)
- Filter dropdowns: Study Year, Faculty
- View uploaded document
- Approve / Reject buttons

**POST `/doctor/approve/<report_id>`**
- Update report status to `doctor_approved`
- Notify student: "Your medical report has been approved by Campus Doctor"
- Notify appropriate HOD: "New medical report forwarded for your approval"

**POST `/doctor/reject/<report_id>`**
- Require rejection reason (validated)
- Update report status to `doctor_rejected`
- Notify student with reason
- Notify HOD with reason

---

### 6. HOD Features

#### [NEW] `routes/hod.py`

**GET `/hod/dashboard`**
- Show only `doctor_approved` reports for HOD's department
- Pending registration requests (with ID images for verification)
- Approve / Reject buttons for both registrations and reports

**POST `/hod/approve-report/<report_id>`**
- Update status to `hod_approved`
- Notify student: "Your medical report has been fully approved"
- Notify doctor: "Report approved by HOD"

**POST `/hod/reject-report/<report_id>`**
- Require rejection reason
- Update status to `hod_rejected`
- Notify student and doctor with reason

**POST `/hod/approve-registration/<reg_id>`**
- Move from `pending_registrations` to `users`
- Notify student (future — they can now login)

**POST `/hod/reject-registration/<reg_id>`**
- Update status to `rejected` in `pending_registrations`

---

### 7. Notification System

#### [NEW] `routes/notifications.py`

**GET `/api/notifications`**
- Return unread notifications for current user (JSON)

**POST `/api/notifications/mark-read/<id>`**
- Mark notification as read

Frontend: Bell icon in navbar with badge count, dropdown showing recent notifications.

---

### 8. Frontend — Templates & Styling

#### [NEW] `templates/base.html`
- Responsive sidebar navigation (role-specific links)
- Top navbar with notification bell, user info, logout
- EUSL branding: logo, campus colors
- Content area with `{% block content %}`

#### [NEW] `templates/login.html`
- Clean card-based login form
- EUSL logo + campus imagery
- Single form for all roles (no role selector visible)
- Link to student registration

#### [NEW] `templates/register.html`
- Multi-field registration form
- Dynamic department dropdown based on faculty selection
- ID upload (front + back) with preview
- Password strength indicator
- Auto-generated username preview

#### [NEW] `templates/student/dashboard.html`
- Welcome card with student info
- Reports table with status badges (color-coded)
- Quick-submit button

#### [NEW] `templates/student/submit_report.html`
- Auto-filled fields (readonly)
- Date pickers with validation feedback
- File upload with drag-and-drop
- Day count display

#### [NEW] `templates/doctor/dashboard.html`
- Reports table with filters (study year, faculty)
- Expand row to view details / document
- Approve/Reject action buttons
- Reject modal with reason textarea
- Pending registration requests section

#### [NEW] `templates/hod/dashboard.html`
- Doctor-approved reports table
- Registration verification section with ID image viewer
- Approve/Reject actions with reason modal

#### [NEW] `static/css/style.css`
- CSS custom properties for EUSL branding:
  - `--primary: #920F0F` (deep red/maroon)
  - `--primary-dark: #6d0b0b`
  - `--accent: #FFB56D` (gold)
  - `--bg-dark: #1a1a2e`
  - `--bg-card: #16213e`
  - `--text: #e8e8e8`
- Dark mode by default
- Glassmorphism cards
- Responsive sidebar (collapsible on mobile)
- Status badges: pending (yellow), approved (green), rejected (red)
- Smooth transitions and hover effects
- Modern typography (Google Fonts: Inter)

#### [NEW] `static/js/main.js`
- Faculty → Department dropdown cascade
- Date validation (14-day rule) with live feedback
- Notification polling (every 30s)
- File upload preview
- Password strength checker
- AJAX form submissions where appropriate
- Modal handling for reject reasons

---

### 9. Generated Assets

#### [NEW] `static/images/logo.png`
- AI-generated EUSL Trincomalee campus logo placeholder

#### [NEW] `static/images/fas.png`, `fcbs.png`, `siddha.png`
- AI-generated faculty representation images

---

## Workflow Summary

```mermaid
sequenceDiagram
    participant S as Student
    participant D as Campus Doctor
    participant H as HOD

    S->>S: Register (with ID upload)
    S->>H: Registration request sent
    H->>S: Approve/Reject registration
    S->>S: Login (if approved)
    S->>D: Submit medical report
    D->>D: Review report
    alt Approved
        D->>S: Notification: Approved by Doctor
        D->>H: Forward to HOD
        H->>H: Review report
        alt Approved
            H->>S: Notification: Fully Approved
            H->>D: Notification: HOD Approved
        else Rejected
            H->>S: Notification: Rejected by HOD (with reason)
            H->>D: Notification: Rejected by HOD (with reason)
        end
    else Rejected
        D->>S: Notification: Rejected (with reason)
        D->>H: Notification: Rejected (with reason)
    end
```

---

## Verification Plan

### Automated Tests
1. **Server startup:** `python app.py` — verify Flask starts without errors
2. **Registration flow:** Register a student → verify pending_registrations in MongoDB
3. **Login:** Test all 3 roles (student, doctor, HOD)
4. **Report submission:** Submit a report → verify it appears on doctor dashboard
5. **Approval chain:** Doctor approve → verify HOD sees it → HOD approve → verify student notification
6. **Date validation:** Test 14-day rule enforcement
7. **Password validation:** Test uppercase + special char requirements

### Manual Verification
- Browser walkthrough of complete workflow
- Responsive design check (resize browser)
- File upload test (PDF and image)
- Notification badge updates in real-time
