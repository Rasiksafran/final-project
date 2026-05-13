# Online Medical Report Submission System
## Trincomalee Campus — Eastern University of Sri Lanka

**GitHub Repository:** [https://github.com/Rasiksafran/online-medical-submission-for-trincomalee-campus.git](https://github.com/Rasiksafran/online-medical-submission-for-trincomalee-campus.git)

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [System Architecture](#4-system-architecture)
5. [Technology Stack](#5-technology-stack)
6. [System Design](#6-system-design)
7. [Database Design](#7-database-design)
8. [Module Description](#8-module-description)
9. [User Roles & Access Control](#9-user-roles--access-control)
10. [Key Features](#10-key-features)
11. [Project Structure](#11-project-structure)
12. [Installation & Setup](#12-installation--setup)
13. [Usage Guide](#13-usage-guide)
14. [Security Measures](#14-security-measures)
15. [Screenshots](#15-screenshots)
16. [Future Enhancements](#16-future-enhancements)
17. [Conclusion](#17-conclusion)

---

## 1. Introduction

The **Online Medical Report Submission System** is a web-based application developed for the **Trincomalee Campus of the Eastern University of Sri Lanka**. It digitizes the medical leave request process by providing a centralized platform where students can submit medical certificates online, campus doctors can verify them, and Heads of Departments (HODs) can give final approval — all within a structured, transparent workflow.

The system replaces the traditional paper-based medical report submission process, eliminating physical document handling, reducing processing delays, and maintaining a complete digital audit trail of all medical leave requests.

---

## 2. Problem Statement

The existing manual medical report submission process at Trincomalee Campus suffers from several issues:

- **Time-consuming:** Students must physically submit paper medical certificates to multiple offices
- **Tracking difficulty:** No centralized system to track the status of submitted reports
- **Document loss:** Paper documents can be lost or misplaced during the multi-step approval process
- **No verification:** Lack of a structured verification process for student identity during registration
- **Delayed approvals:** Reports can sit unprocessed for extended periods without notification
- **No deadline enforcement:** The 14-day submission rule is difficult to enforce manually

---

## 3. Objectives

1. Develop a web-based platform for online medical report submission and approval
2. Implement a role-based access control system for Students, Campus Doctor, and HODs
3. Enforce the 14-day medical certificate submission rule through automated date validation
4. Provide a student identity verification system during registration using ID card uploads
5. Create a real-time notification system to keep all stakeholders informed
6. Maintain a complete digital record of all medical reports and their approval status
7. Provide separate dashboards for each user role with relevant statistics and actions

---

## 4. System Architecture

The application follows a **Model-View-Controller (MVC)** architectural pattern built on Flask's Blueprint system.

```
┌─────────────────────────────────────────────────────┐
│                   CLIENT BROWSER                     │
│         (HTML / CSS / JavaScript)                     │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP Requests
                       ▼
┌─────────────────────────────────────────────────────┐
│                  FLASK APPLICATION                    │
│  ┌─────────┐ ┌──────────┐ ┌─────┐ ┌──────────────┐ │
│  │ Auth BP │ │Student BP│ │Doc BP│ │   HOD BP     │ │
│  └────┬────┘ └────┬─────┘ └──┬──┘ └──────┬───────┘ │
│       │           │          │            │         │
│  ┌────▼───────────▼──────────▼────────────▼───────┐ │
│  │              UTILITY LAYER                      │ │
│  │  auth_helpers.py │ validators.py │ db.py        │ │
│  └────────────────────────┬────────────────────────┘ │
└───────────────────────────┬─────────────────────────┘
                            │
                            ▼
               ┌────────────────────────┐
               │       MongoDB          │
               │  ┌──────┐ ┌────────┐   │
               │  │users │ │reports │   │
               │  ├──────┤ ├────────┤   │
               │  │pend_ │ │notifi- │   │
               │  │regs  │ │cations │   │
               │  └──────┘ └────────┘   │
               └────────────────────────┘
```

---

## 5. Technology Stack

| Layer        | Technology                     | Purpose                              |
|--------------|-------------------------------|--------------------------------------|
| **Frontend** | HTML5, CSS3, JavaScript       | User interface and client-side logic |
| **Backend**  | Python 3.11, Flask            | Server-side application framework    |
| **Database** | MongoDB                       | NoSQL document storage               |
| **Styling**  | Custom CSS, Font Awesome 6.5  | UI design and iconography            |
| **Fonts**    | Google Fonts (Inter)          | Typography                           |
| **Security** | Werkzeug (pbkdf2:sha256)      | Password hashing                     |
| **Config**   | python-dotenv                 | Environment variable management      |
| **Driver**   | PyMongo                       | MongoDB Python driver                |

---

## 6. System Design

### 6.1 System Workflow

```
Student Registration:
  Student → Submit Registration (with ID card) → HOD Reviews ID → Approve/Reject → Student Can Login

Medical Report Submission:
  Student → Submit Report → Campus Doctor Reviews → Approve/Reject
                                    │
                                    ▼ (If Approved)
                            HOD Final Review → Approve/Reject → Student Notified

Password Reset:
  Student → Enter Reg No + Index No → Identity Verified → Set New Password
```

### 6.2 Data Flow Diagram

```
Level 0 (Context Diagram):
┌──────────┐    Submit Report     ┌──────────────┐    Approve/Reject    ┌──────────┐
│ Student  │ ──────────────────► │   System     │ ◄────────────────── │  Doctor  │
│          │ ◄────────────────── │              │ ──────────────────► │          │
└──────────┘   Status/Notifs     │              │    Report Data      └──────────┘
                                 │              │
                                 │              │    Approve/Reject    ┌──────────┐
                                 │              │ ◄────────────────── │   HOD    │
                                 │              │ ──────────────────► │          │
                                 └──────────────┘    Report + Regs    └──────────┘
```

---

## 7. Database Design

### 7.1 Collections

#### `users` Collection
Stores approved student accounts.

| Field           | Type     | Description                          |
|-----------------|----------|--------------------------------------|
| `_id`           | ObjectId | Auto-generated unique identifier     |
| `username`      | String   | Auto-generated (e.g., `2021COM66`)   |
| `password`      | String   | Hashed using pbkdf2:sha256           |
| `full_name`     | String   | Student's full name                  |
| `reg_number`    | String   | e.g., `EUSL/TC/IS/2021/COM/66`      |
| `index_number`  | String   | e.g., `21COM517`                     |
| `study_year`    | String   | e.g., `2021/2022`                    |
| `faculty`       | String   | FAS / FCBS / Siddha                  |
| `department`    | String   | Department full name                 |

#### `pending_registrations` Collection
Stores registrations awaiting HOD approval.

| Field           | Type     | Description                          |
|-----------------|----------|--------------------------------------|
| `_id`           | ObjectId | Auto-generated unique identifier     |
| `username`      | String   | Auto-generated username              |
| `password`      | String   | Hashed password                      |
| `full_name`     | String   | Student's full name                  |
| `reg_number`    | String   | Registration number                  |
| `index_number`  | String   | Index number                         |
| `study_year`    | String   | Study year                           |
| `faculty`       | String   | Faculty name                         |
| `department`    | String   | Department name                      |
| `id_front`      | String   | Filename of ID card front image      |
| `id_back`       | String   | Filename of ID card back image       |
| `status`        | String   | `pending` / `approved` / `rejected`  |
| `created_at`    | DateTime | Timestamp of submission              |

#### `reports` Collection
Stores submitted medical reports.

| Field                | Type     | Description                          |
|----------------------|----------|--------------------------------------|
| `_id`                | ObjectId | Auto-generated unique identifier     |
| `student_username`   | String   | Student's username                   |
| `student_name`       | String   | Student's full name                  |
| `reg_number`         | String   | Registration number                  |
| `index_number`       | String   | Index number                         |
| `study_year`         | String   | Study year                           |
| `faculty`            | String   | Faculty                              |
| `department`         | String   | Department                           |
| `medical_file`       | String   | Uploaded medical document filename   |
| `medical_given_date` | String   | Date on medical certificate          |
| `leave_from`         | String   | Leave start date                     |
| `leave_to`           | String   | Leave end date                       |
| `leave_days`         | Integer  | Number of leave days                 |
| `submitted_at`       | DateTime | Submission timestamp                 |
| `status`             | String   | Current workflow status              |
| `doctor_action`      | Object   | `{action, reason, acted_at}`         |
| `hod_action`         | Object   | `{action, reason, acted_at}`         |

#### `notifications` Collection
Stores in-app notifications.

| Field        | Type     | Description                          |
|--------------|----------|--------------------------------------|
| `_id`        | ObjectId | Auto-generated unique identifier     |
| `recipient`  | String   | Username of notification recipient   |
| `message`    | String   | Notification message content         |
| `type`       | String   | Notification type identifier         |
| `is_read`    | Boolean  | Read/unread status                   |
| `created_at` | DateTime | Timestamp                            |

### 7.2 Indexes

| Collection             | Index Field   | Purpose                           |
|------------------------|---------------|-----------------------------------|
| `users`                | `username`    | Fast login lookup                 |
| `pending_registrations`| `username`    | Duplicate registration check      |
| `reports`              | `student_username` | Student's reports query      |
| `notifications`        | `recipient`   | User's notifications query        |

---

## 8. Module Description

### 8.1 Authentication Module (`routes/auth.py`)

| Function             | Description                                          |
|----------------------|------------------------------------------------------|
| `login()`            | Unified login for all roles (Student, Doctor, HOD)   |
| `register()`         | Student registration with ID card upload             |
| `forgot_password()`  | 2-step password reset (verify identity → set new)    |
| `logout()`           | Session clearing and redirect                        |

### 8.2 Student Module (`routes/student.py`)

| Function             | Description                                          |
|----------------------|------------------------------------------------------|
| `dashboard()`        | Student dashboard with stats, reports, notifications |
| `submit_report()`    | Medical report submission with date & file validation|

### 8.3 Doctor Module (`routes/doctor.py`)

| Function             | Description                                          |
|----------------------|------------------------------------------------------|
| `dashboard()`        | Doctor dashboard with all submitted reports          |
| `approve_report()`   | Approve report and forward to HOD                    |
| `reject_report()`    | Reject report with mandatory reason                  |

### 8.4 HOD Module (`routes/hod.py`)

| Function                  | Description                                     |
|---------------------------|-------------------------------------------------|
| `dashboard()`             | HOD dashboard with reports and pending registrations |
| `approve_registration()`  | Approve student account after ID verification   |
| `reject_registration()`   | Reject student registration request             |
| `approve_report()`        | Final approval of medical report                |
| `reject_report()`         | Final rejection with mandatory reason           |

### 8.5 Notification Module (`routes/notifications.py`)

| Function             | Description                                          |
|----------------------|------------------------------------------------------|
| `get_notifications()`| Fetch unread notifications (JSON API)                |
| `mark_read()`        | Mark individual notification as read                 |
| `mark_all_read()`    | Mark all notifications as read                       |

### 8.6 Utility Modules

| File               | Functions                                             |
|--------------------|-------------------------------------------------------|
| `utils/db.py`      | MongoDB connection singleton, index creation          |
| `utils/auth_helpers.py` | Password hashing, validation, username generation, login_required decorator |
| `utils/validators.py`   | Date validation (14-day rule), file upload validation |

---

## 9. User Roles & Access Control

### 9.1 Student
- Self-register with ID card verification (requires HOD approval)
- Submit medical reports with supporting documents
- View report status and history
- Receive notifications on report status changes
- Reset password using Registration Number + Index Number

### 9.2 Campus Doctor
- Fixed credentials (configured in `.env`)
- View all submitted medical reports
- Filter reports by study year, faculty, and status
- Approve reports (forwards to HOD) or reject with reason
- Receive notifications on new submissions

### 9.3 Head of Department (HOD)
- Fixed credentials per department (configured in `.env`)
- Verify student identity during registration (view ID card images)
- Approve or reject student registrations
- Give final approval or rejection for medical reports
- Receive notifications on forwarded reports

### 9.4 Department Mapping

| Faculty | Department                          | Dept Code | HOD Username |
|---------|-------------------------------------|-----------|-------------|
| FAS     | Computer Science                    | COM       | `hod_cs`    |
| FAS     | Physical Science                    | PS        | `hod_ps`    |
| FCBS    | Business and Management Studies     | BMS       | `hod_bms`   |
| FCBS    | Languages and Communication Studies | LCS       | `hod_lcs`   |
| Siddha  | Siddha Medicine                     | SM        | `hod_sm`    |

---

## 10. Key Features

### 10.1 Auto-Generated Username
When a student enters their registration number (e.g., `EUSL/TC/IS/2021/COM/66`), the system automatically generates a username by extracting the year, department code, and number → `2021COM66`. This is shown as a live preview during registration.

### 10.2 ID Card Verification
Students must upload front and back images of their student ID card during registration. The respective department HOD receives a notification and can view the ID images to verify the student's identity before approving account creation.

### 10.3 14-Day Date Validation
The medical given date must be within 14 days of the current date (Sri Lankan timezone). The date picker automatically:
- Disables dates more than 14 days in the past
- Disables future dates
- Shows live validation feedback with day calculations

### 10.4 Two-Level Approval Workflow
```
Student submits → Doctor reviews → (Approve) → HOD reviews → (Approve) → Complete
                                → (Reject)  → Student notified
                                               → (Reject)  → Student notified
```

### 10.5 Real-Time Notification System
- In-app notification bell with unread badge count
- Auto-polling every 30 seconds for new notifications
- Full notification history on student dashboard
- Notifications triggered at every workflow step

### 10.6 Forgot Password System
Two-step identity verification:
1. Student enters Registration Number + Index Number
2. If both match, student can set a new password (with strength validation)

### 10.7 Password Security
- Minimum 8 characters required
- At least 1 uppercase letter required
- At least 1 special symbol required
- Passwords hashed using `pbkdf2:sha256` algorithm
- Live password strength indicator during registration

### 10.8 Split Login Page with Rotating Content
- Campus images rotate every 5 seconds with smooth crossfade
- Important notices rotate every 4 seconds with slide animation
- Responsive layout (stacks vertically on mobile)

---

## 11. Project Structure

```
online-medical-submission-for-trincomalee-campus/
│
├── app.py                              # Flask application entry point
├── config.py                           # Configuration loader (from .env)
├── requirements.txt                    # Python dependencies
├── .env                                # Environment variables (credentials)
├── .gitignore                          # Git ignore rules
│
├── routes/                             # Flask Blueprints (Controllers)
│   ├── __init__.py
│   ├── auth.py                         # Login, Register, Forgot Password, Logout
│   ├── student.py                      # Student dashboard & report submission
│   ├── doctor.py                       # Doctor dashboard & report review
│   ├── hod.py                          # HOD dashboard, registration & report review
│   └── notifications.py               # Notification API endpoints
│
├── utils/                              # Utility modules
│   ├── __init__.py
│   ├── db.py                           # MongoDB connection & index setup
│   ├── auth_helpers.py                 # Password hashing, username generation
│   └── validators.py                   # Date & file validation functions
│
├── templates/                          # Jinja2 HTML templates (Views)
│   ├── base.html                       # Base layout with sidebar & topnav
│   ├── login.html                      # Split login page with image carousel
│   ├── register.html                   # Student registration form
│   ├── forgot_password.html            # Password reset (2-step)
│   ├── student/
│   │   ├── dashboard.html              # Student dashboard
│   │   └── submit_report.html          # Medical report submission form
│   ├── doctor/
│   │   └── dashboard.html              # Doctor dashboard with filters
│   └── hod/
│       └── dashboard.html              # HOD dashboard with registrations
│
├── static/                             # Static assets
│   ├── css/
│   │   └── style.css                   # Global stylesheet (light mode)
│   ├── js/
│   │   └── main.js                     # Frontend logic (cascades, validation, notifications)
│   └── images/                         # Logo, campus images, faculty images
│
├── uploads/                            # Uploaded files (ID cards, medical docs)
└── images/                             # Source campus images
```

---

## 12. Installation & Setup

### 12.1 Prerequisites

- Python 3.8 or higher
- MongoDB (running locally or cloud instance)
- Git

### 12.2 Clone the Repository

```bash
git clone https://github.com/Rasiksafran/online-medical-submission-for-trincomalee-campus.git
cd online-medical-submission-for-trincomalee-campus
```

### 12.3 Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `Flask` — Web framework
- `pymongo` — MongoDB driver
- `python-dotenv` — Environment variable loader
- `Werkzeug` — Password hashing (bundled with Flask)

### 12.4 Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
MONGO_URI=mongodb://localhost:27017/campus_medical

# Doctor Credentials
DOCTOR_USERNAME=doctor
DOCTOR_PASSWORD=doctor123

# HOD Credentials
HOD_FAS_CS_USERNAME=hod_cs
HOD_FAS_CS_PASSWORD=hod_cs123
HOD_FAS_PS_USERNAME=hod_ps
HOD_FAS_PS_PASSWORD=hod_ps123
HOD_FCBS_BMS_USERNAME=hod_bms
HOD_FCBS_BMS_PASSWORD=hod_bms123
HOD_FCBS_LCS_USERNAME=hod_lcs
HOD_FCBS_LCS_PASSWORD=hod_lcs123
HOD_SIDDHA_SM_USERNAME=hod_sm
HOD_SIDDHA_SM_PASSWORD=hod_sm123
```

### 12.5 Start MongoDB

Ensure MongoDB is running on your machine:

```bash
mongod
```

### 12.6 Run the Application

```bash
python app.py
```

The application will start at `http://127.0.0.1:5001`

---

## 13. Usage Guide

### 13.1 Student Registration Flow

1. Navigate to the login page and click **"Create an account"**
2. Fill in Registration Number (e.g., `EUSL/TC/IS/2021/COM/66`)
3. Username auto-generates as `2021COM66`
4. Select Faculty → Department dropdown populates with codes
5. Upload front and back of Student ID card
6. Set password (8+ chars, 1 uppercase, 1 special symbol)
7. Submit — Registration goes to respective HOD for approval
8. After HOD approval, student can log in

### 13.2 Medical Report Submission

1. Log in as a student
2. Click **"New Report"** on the dashboard
3. Profile fields are auto-filled (readonly)
4. Select Medical Given Date (only last 14 days selectable)
5. Select Leave From and Leave To dates
6. Upload medical document (PDF/Image, max 5MB)
7. Submit — Report goes to Campus Doctor

### 13.3 Doctor Review

1. Log in as Doctor (`doctor` / `doctor123`)
2. View all submitted reports on the dashboard
3. Use filters to sort by year, faculty, or status
4. Click ✓ to approve (forwards to HOD) or ✗ to reject (with reason)

### 13.4 HOD Review

1. Log in as HOD (e.g., `hod_cs` / `hod_cs123`)
2. **Pending Registrations:** View student ID cards → Approve or Reject
3. **Medical Reports:** View doctor-approved reports → Give final approval or rejection

---

## 14. Security Measures

| Security Aspect          | Implementation                                    |
|--------------------------|---------------------------------------------------|
| Password Storage         | Hashed with `pbkdf2:sha256` (never stored plain)  |
| Password Policy          | Min 8 chars, 1 uppercase, 1 special symbol         |
| Session Management       | Flask secure sessions with secret key              |
| Route Protection         | `@login_required` decorator with role checking     |
| File Upload Validation   | Extension whitelist (PDF, PNG, JPG), 5MB limit     |
| Input Validation         | Server-side regex for registration number format   |
| Credentials Management   | All credentials in `.env` (not hardcoded)          |
| CSRF Protection          | Form-based submissions with session tokens         |
| ID Verification          | Manual HOD review of uploaded student ID images    |

---

## 15. Screenshots

### Login Page
Split layout with rotating campus images on the left and login form on the right. Important notices rotate with smooth animations.

### Student Registration
Multi-field form with live username preview, faculty-department cascade dropdown with department codes, ID card upload areas, and password strength indicator.

### Student Dashboard
- Stats cards (Total Reports, Pending, Approved, Rejected)
- Profile information card
- Medical reports table with status badges
- Full notification history section

### Doctor Dashboard
- Stats overview (Total, Pending, Approved, Rejected)
- Filterable reports table
- One-click approve/reject actions

### HOD Dashboard
- Pending student registrations with ID card preview
- Medical reports with Registration Number and Index Number columns
- Approve/reject actions with rejection reason modal

---

## 16. Future Enhancements

1. **Email Notifications:** Integrate SMTP for email alerts on status changes
2. **PDF Report Generation:** Allow downloading approved reports as PDF
3. **Analytics Dashboard:** Charts and graphs for medical leave trends
4. **Mobile App:** React Native or Flutter mobile companion app
5. **WebSocket Notifications:** Real-time push notifications using Flask-SocketIO
6. **Cloud Storage:** Migrate file uploads to AWS S3 or Google Cloud Storage
7. **Multi-language Support:** Sinhala and Tamil language options
8. **Audit Logging:** Complete action logging for administrative review
9. **Batch Processing:** Allow HODs to approve/reject multiple reports at once
10. **Calendar Integration:** Academic calendar integration for leave date validation

---

## 17. Conclusion

The Online Medical Report Submission System successfully digitizes the medical leave process at the Trincomalee Campus of the Eastern University of Sri Lanka. The system provides:

- A **secure, role-based** platform for three distinct user types
- An **automated workflow** with two-level approval (Doctor → HOD)
- **Identity verification** through student ID card uploads
- **Strict date enforcement** with the 14-day submission rule
- **Real-time notifications** keeping all stakeholders informed
- A **responsive, modern UI** with the university's branding

The system eliminates paper-based inefficiencies, reduces processing time, prevents document loss, and provides complete transparency in the medical report approval process.

---

**Developed for:** Eastern University of Sri Lanka — Trincomalee Campus  
**Technology:** Python Flask + MongoDB + HTML/CSS/JavaScript  
**Repository:** [GitHub](https://github.com/Rasiksafran/online-medical-submission-for-trincomalee-campus.git)
