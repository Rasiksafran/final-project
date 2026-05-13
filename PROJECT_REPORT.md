# Campus Medical Report System
## Project Report

### Eastern University of Sri Lanka — Trincomalee Campus

---

## 1. Introduction

### 1.1 Project Overview
The **Campus Medical Report System** is a full-stack web application designed to digitize and streamline the medical leave request process at the Eastern University of Sri Lanka, Trincomalee Campus. The system replaces the traditional paper-based workflow with a secure, role-based digital platform that enables students to submit medical reports online, and allows the Campus Doctor and Heads of Department (HODs) to review and approve or reject submissions efficiently.

### 1.2 Problem Statement
The existing paper-based medical report submission process at the university faces several challenges:
- Manual handling leads to delays and lost paperwork
- No standardized tracking of report statuses
- Lack of accountability in the approval chain
- Students cannot verify the current status of their submissions
- HODs have no centralized view of department medical leaves

### 1.3 Objectives
1. Develop a secure, role-based web application with three user roles: Student, Campus Doctor, and HOD
2. Implement a multi-stage approval workflow with real-time notification tracking
3. Enforce university policies (14-day submission rule, ID verification for registration)
4. Provide dashboard analytics for each role
5. Ensure responsive design for accessibility across devices

### 1.4 Scope
The system covers:
- Student registration with ID verification and HOD approval
- Medical report submission with file upload and date validation
- Two-level approval workflow (Doctor → HOD)
- In-app notification system
- Password management (registration, forgot password)
- Dashboard analytics per role

---

## 2. Literature Review / Background

### 2.1 Related Systems
University management systems worldwide are increasingly moving toward digital platforms. Systems such as Student Information Systems (SIS) and Learning Management Systems (LMS) have paved the way for digitizing administrative workflows. However, specialized medical leave management systems for universities remain limited, particularly in the Sri Lankan context.

### 2.2 Technology Selection Rationale

| Technology | Purpose | Justification |
|-----------|---------|---------------|
| Python (Flask) | Backend framework | Lightweight, modular with Blueprint support, ideal for mid-scale web apps |
| MongoDB | Database | Schema-flexible NoSQL database, suited for varied document structures (reports, users, notifications) |
| HTML/CSS/JS | Frontend | Universal web technologies ensuring broad compatibility |
| Werkzeug | Security | Industry-standard password hashing (PBKDF2-SHA256) |
| python-dotenv | Configuration | Secure credential management via environment variables |

---

## 3. System Design

### 3.1 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Client (Browser)                      │
│              HTML / CSS / JavaScript                     │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP Requests
┌──────────────────────▼──────────────────────────────────┐
│                  Flask Application                       │
│  ┌──────────┐ ┌──────────┐ ┌──────┐ ┌────────────────┐ │
│  │ Auth BP  │ │Student BP│ │Doc BP│ │    HOD BP      │ │
│  └────┬─────┘ └────┬─────┘ └──┬───┘ └──────┬─────────┘ │
│       │            │          │             │           │
│  ┌────▼────────────▼──────────▼─────────────▼─────────┐ │
│  │              Utility Layer                          │ │
│  │  db.py │ auth_helpers.py │ validators.py            │ │
│  └────────────────────┬───────────────────────────────┘ │
└───────────────────────┬─────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────┐
│                    MongoDB                               │
│  Collections: users, pending_registrations,              │
│               reports, notifications                     │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Project Structure

```
final project/
├── app.py                              # Main Flask entry point
├── config.py                           # Configuration loader (.env)
├── requirements.txt                    # Python dependencies
├── .env                                # Environment variables (credentials)
├── uploads/                            # Uploaded files (medical docs, IDs)
│
├── routes/                             # Flask Blueprints
│   ├── auth.py                         # Login, Register, Forgot Password, Logout
│   ├── student.py                      # Student dashboard & report submission
│   ├── doctor.py                       # Doctor dashboard & approval workflow
│   ├── hod.py                          # HOD dashboard, registration & report approval
│   └── notifications.py               # Notification API endpoints
│
├── utils/                              # Utility modules
│   ├── db.py                           # MongoDB singleton connection + indexing
│   ├── auth_helpers.py                 # Password hashing, validation, decorators
│   └── validators.py                   # Date (14-day rule) & file validation
│
├── static/
│   ├── css/style.css                   # Global stylesheet
│   ├── js/main.js                      # Frontend logic (cascading dropdowns, etc.)
│   └── images/                         # Logo, campus & faculty images
│
└── templates/
    ├── base.html                       # Base layout (sidebar, topnav, notifications)
    ├── login.html                      # Split-layout login page
    ├── register.html                   # Student registration form
    ├── forgot_password.html            # Password reset (2-step verification)
    ├── student/
    │   ├── dashboard.html              # Student dashboard + notification section
    │   └── submit_report.html          # Medical report submission form
    ├── doctor/
    │   └── dashboard.html              # Doctor dashboard with filters
    └── hod/
        └── dashboard.html              # HOD dashboard (registrations + reports)
```

### 3.3 Database Schema

#### 3.3.1 `users` Collection
| Field | Type | Description |
|-------|------|-------------|
| username | String | Auto-generated (e.g., 2021COM66) |
| password | String | PBKDF2-SHA256 hashed |
| full_name | String | Student's full name |
| reg_number | String | EUSL/TC/IS/YYYY/DEPT/NN |
| index_number | String | e.g., 21COM517 |
| study_year | String | e.g., 2021/2022 |
| faculty | String | FAS, FCBS, or Siddha |
| department | String | Full department name |

#### 3.3.2 `pending_registrations` Collection
| Field | Type | Description |
|-------|------|-------------|
| username | String | Auto-generated username |
| password | String | Hashed password |
| full_name | String | Student's full name |
| reg_number | String | Registration number |
| index_number | String | Index number |
| study_year | String | Academic year |
| faculty | String | Faculty code |
| department | String | Department name |
| id_front | String | Front ID image filename |
| id_back | String | Back ID image filename |
| status | String | "pending", "approved", or "rejected" |
| created_at | DateTime | Submission timestamp |

#### 3.3.3 `reports` Collection
| Field | Type | Description |
|-------|------|-------------|
| student_username | String | Submitting student |
| student_name | String | Student's full name |
| reg_number | String | Registration number |
| index_number | String | Index number |
| study_year | String | Academic year |
| faculty | String | Faculty code |
| department | String | Department name |
| medical_file | String | Uploaded document filename |
| medical_given_date | String | Date of medical certificate |
| leave_from | String | Leave start date |
| leave_to | String | Leave end date |
| leave_days | Integer | Calculated leave duration |
| submitted_at | DateTime | Submission timestamp |
| status | String | pending / doctor_approved / doctor_rejected / hod_approved / hod_rejected |
| doctor_action | Object | {action, reason, acted_at} |
| hod_action | Object | {action, reason, acted_at} |

#### 3.3.4 `notifications` Collection
| Field | Type | Description |
|-------|------|-------------|
| recipient | String | Username of recipient |
| message | String | Notification text |
| type | String | Notification category |
| is_read | Boolean | Read status |
| created_at | DateTime | Creation timestamp |

---

## 4. Implementation

### 4.1 Authentication System

#### 4.1.1 Role-Based Access
The system supports three roles with different authentication mechanisms:
- **Students**: Register via the registration form → credentials stored in MongoDB
- **Campus Doctor**: Fixed credentials loaded from `.env` environment file
- **HODs** (5 departments): Fixed credentials loaded from `.env` per department

A single unified login page handles all three roles. The system checks credentials in order: Doctor → HOD → Student.

#### 4.1.2 Student Registration Flow
1. Student fills registration form with personal details
2. System validates registration number format: `EUSL/TC/IS/YYYY/DEPT/NN`
3. Username is auto-generated (e.g., `EUSL/TC/IS/2021/COM/66` → `2021COM66`)
4. Student uploads front and back of student ID card
5. Password must contain: minimum 8 characters, 1 uppercase letter, 1 special symbol
6. Registration is saved as "pending" in `pending_registrations` collection
7. Notification is sent to the relevant HOD
8. HOD verifies student ID and approves/rejects
9. Upon approval, student record moves to `users` collection

#### 4.1.3 Department Code Mapping
| Faculty | Department | Code |
|---------|-----------|------|
| FAS | Computer Science | COM |
| FAS | Physical Science | PS |
| FCBS | Languages and Communication Studies | LCS |
| FCBS | Business and Management Studies | BMS |
| Siddha | Siddha Medicine | SM |

#### 4.1.4 Forgot Password
Two-step identity verification:
1. Student enters Registration Number + Index Number
2. If both match a registered user, system allows password reset
3. New password must meet the same strength requirements

### 4.2 Medical Report Submission

#### 4.2.1 Submission Form
- Auto-filled fields: Username, Full Name, Study Year, Faculty, Department
- Date fields: Medical Given Date, Leave From, Leave To
- File upload: PDF, PNG, JPG (max 5MB)

#### 4.2.2 Date Validation (14-Day Rule)
- **Client-side**: Medical Given Date picker restricts selection to only the last 14 days using `min` and `max` HTML attributes, calculated in Sri Lankan timezone (Asia/Colombo)
- **Server-side**: Backend validates that `medical_given_date` is not more than 14 days before the submission date
- Future dates are blocked on all date fields
- Leave end date must be ≥ leave start date

### 4.3 Approval Workflow

```
Student submits report
        │
        ▼
   [Status: pending]
        │
        ▼
Campus Doctor reviews
   ┌────┴────┐
   ▼         ▼
Approve    Reject
   │         │
   ▼         ▼
[doctor_   [doctor_
approved]  rejected]
   │         │
   ▼         ▼
HOD       Student
reviews   notified
   │
┌──┴──┐
▼     ▼
Approve Reject
   │     │
   ▼     ▼
[hod_  [hod_
approved] rejected]
   │     │
   ▼     ▼
Student + Student +
Doctor    Doctor
notified  notified
```

### 4.4 Notification System
- In-app notifications with bell icon and unread badge count
- Automatic polling every 30 seconds via JavaScript `fetch()`
- Full notification history displayed on student dashboard
- Notifications generated at every workflow transition:
  - Student submits → Doctor notified
  - Doctor approves → Student + HOD notified
  - Doctor rejects → Student + HOD notified
  - HOD approves/rejects → Student + Doctor notified

### 4.5 Security Measures
1. **Password Hashing**: PBKDF2-SHA256 via Werkzeug
2. **Session Management**: Flask server-side sessions with secret key
3. **Route Protection**: `@login_required` decorator with role checking
4. **Input Validation**: Server-side validation on all form submissions
5. **File Validation**: Extension whitelist + size limit (5MB)
6. **Credential Isolation**: All sensitive credentials in `.env` file (not hardcoded)
7. **Secure Filenames**: UUID-based filenames prevent path traversal

---

## 5. User Interfaces

### 5.1 Login Page
- Split-layout design with campus images on the left
- Rotating background images (campus gate, FAS, FCBS, Siddha faculty)
- Rotating important notices about system rules
- Login form on the right with EUSL branding

### 5.2 Registration Page
- Step-by-step form with real-time username preview
- Faculty → Department cascading dropdown with department codes
- Drag-and-drop ID card upload (front + back)
- Password strength indicator (weak/medium/strong)

### 5.3 Student Dashboard
- Stats cards: Total Reports, Pending, Approved, Rejected
- Profile information card
- Medical reports table with status badges and file links
- Full notification history section with timestamps and read status

### 5.4 Doctor Dashboard
- Stats overview: Total, Pending, Approved, Rejected
- Filterable reports table (by year, faculty, status)
- Approve/Reject actions with reason input for rejections

### 5.5 HOD Dashboard
- Pending student registrations with ID card preview
- Medical reports table with Registration Number and Index Number columns
- Approve/Reject actions for both registrations and reports

### 5.6 Design Theme
- **Mode**: Light mode with clean white cards
- **Branding**: EUSL maroon (#920F0F) sidebar, gold accents
- **Typography**: Inter (Google Fonts)
- **Icons**: Font Awesome 6.5
- **Responsive**: Mobile-friendly with collapsible sidebar

---

## 6. Testing

### 6.1 Functional Testing

| Test Case | Description | Expected Result | Status |
|-----------|-------------|----------------|--------|
| TC-01 | Login page loads | Split-layout with campus images displayed | ✅ Pass |
| TC-02 | Doctor login | Redirects to doctor dashboard | ✅ Pass |
| TC-03 | HOD login | Redirects to HOD dashboard with department context | ✅ Pass |
| TC-04 | Student registration | Form validates, saves to pending_registrations | ✅ Pass |
| TC-05 | Username auto-generation | EUSL/TC/IS/2021/COM/66 → 2021COM66 | ✅ Pass |
| TC-06 | Invalid reg number | Error message displayed | ✅ Pass |
| TC-07 | Weak password | Validation error shown | ✅ Pass |
| TC-08 | Medical date > 14 days | Date picker disables older dates | ✅ Pass |
| TC-09 | Future date selection | Date picker disables future dates | ✅ Pass |
| TC-10 | Report submission | Saves to reports, notifies doctor | ✅ Pass |
| TC-11 | Doctor approve | Status changes, HOD notified | ✅ Pass |
| TC-12 | HOD approve | Status changes, student + doctor notified | ✅ Pass |
| TC-13 | Forgot password verify | Correct reg + index → reset form shown | ✅ Pass |
| TC-14 | Forgot password reset | New password saved, login works | ✅ Pass |
| TC-15 | Notification badge | Updates unread count every 30s | ✅ Pass |

### 6.2 Security Testing

| Test Case | Description | Result |
|-----------|-------------|--------|
| ST-01 | Access student dashboard without login | Redirected to login | ✅ Pass |
| ST-02 | Student accessing doctor routes | Permission denied | ✅ Pass |
| ST-03 | Password stored as hash (not plaintext) | Verified in MongoDB | ✅ Pass |
| ST-04 | File upload with invalid extension | Rejected | ✅ Pass |
| ST-05 | File upload > 5MB | Rejected | ✅ Pass |

---

## 7. Login Credentials

### 7.1 Pre-configured Accounts

| Role | Username | Password | Department |
|------|----------|----------|------------|
| Campus Doctor | doctor | doctor123 | — |
| HOD (CS) | hod_cs | hod_cs123 | Computer Science |
| HOD (PS) | hod_ps | hod_ps123 | Physical Science |
| HOD (BMS) | hod_bms | hod_bms123 | Business & Management |
| HOD (LCS) | hod_lcs | hod_lcs123 | Languages & Communication |
| HOD (SM) | hod_sm | hod_sm123 | Siddha Medicine |

### 7.2 Student Accounts
Students register through the system. Username is auto-generated from the registration number.

---

## 8. Installation & Deployment

### 8.1 Prerequisites
- Python 3.8+
- MongoDB 4.4+ (running on localhost:27017)
- pip (Python package manager)

### 8.2 Installation Steps
```bash
# 1. Navigate to project directory
cd "final project"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Ensure MongoDB is running
# (MongoDB should be running on localhost:27017)

# 4. Start the application
python app.py
```

### 8.3 Access
Open browser and navigate to: `http://127.0.0.1:5001`

### 8.4 Dependencies
```
Flask==3.0.0
pymongo==4.6.0
python-dotenv==1.0.0
Werkzeug==3.0.1
```

---

## 9. Limitations & Future Enhancements

### 9.1 Current Limitations
1. No email/SMS notification integration — notifications are in-app only
2. File storage is local (not cloud-based)
3. No audit trail logging for administrative actions
4. Single-server deployment (no load balancing)

### 9.2 Future Enhancements
1. **Email Notifications**: Integrate SMTP for email alerts on status changes
2. **Cloud Storage**: Migrate file uploads to AWS S3 or similar
3. **WebSocket Notifications**: Replace polling with real-time push via Flask-SocketIO
4. **Report Analytics**: Generate statistical reports on medical leave patterns
5. **Multi-language Support**: Add Tamil and Sinhala language options
6. **Mobile App**: Develop a companion mobile application
7. **Audit Logging**: Track all administrative actions with timestamps

---

## 10. Conclusion

The Campus Medical Report System successfully digitizes the medical leave submission and approval workflow for the Eastern University of Sri Lanka, Trincomalee Campus. The system provides a secure, role-based platform that enforces university policies (14-day submission rule, two-level approval), automates notification delivery, and offers intuitive dashboards for all stakeholders.

The modular Flask architecture with MongoDB ensures scalability, while the responsive light-mode design with EUSL branding provides a professional user experience across all devices. The implementation demonstrates effective use of modern web technologies to solve a real administrative challenge in a university setting.

---

## 11. References

1. Flask Documentation — https://flask.palletsprojects.com/
2. MongoDB Documentation — https://docs.mongodb.com/
3. Werkzeug Security — https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security
4. Python-dotenv — https://pypi.org/project/python-dotenv/
5. Font Awesome Icons — https://fontawesome.com/
6. Google Fonts (Inter) — https://fonts.google.com/specimen/Inter

---

*Prepared for: Eastern University of Sri Lanka, Trincomalee Campus*
*System Version: 1.0*
*Date: May 2026*
