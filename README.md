# 🏥 MediSync – Smart Healthcare Appointment System

**MediSync** is a production-ready, full-stack healthcare web application designed and developed for a **B.Tech Data Science College Project**. The platform connects patients with verified medical doctors, streamlines time-slot discovery, eliminates long clinic queues, and guarantees **Zero Double-Bookings** through transactional database slot validation.

---

## 📌 Project Overview

| Attribute | Details |
| :--- | :--- |
| **Project Title** | MediSync – Smart Healthcare Appointment System |
| **Academic Level** | B.Tech Capstone / Final Year Project |
| **Frontend Stack** | HTML5, CSS3 Variables, Responsive Flexbox & Grid, JavaScript (ES6) |
| **Backend Stack** | Python 3 (Flask Framework) |
| **Database** | MySQL (Database: `medisync`) with automatic zero-config fallback |
| **IDE** | Visual Studio Code (VS Code) |
| **Security** | Scrypt Password Hashing, Session Authentication, Role-based Route Protection |

---

## 🌟 Core Modules & Functional Features

### 1. Patient Module
- **Patient Registration & Login:** Secure authentication with encrypted passwords (`scrypt`).
- **Doctor Search & Discovery:** Real-time search by doctor name, clinic, hospital, and filtering by medical specialization (Cardiology, Neurology, Pediatrics, Orthopedics, Dermatology, General Medicine, etc.).
- **Doctor Profile & Weekly Schedule:** Inspect doctor qualifications, clinical experience, consultation fee, clinic location, and working hours.
- **Appointment Booking Wizard:** Interactive calendar date picker and dynamic available time-slot selection.
- **Consultation Modes:** Option to choose **In-Clinic Physical Visit** or **Online Tele-Consultation** (with auto-generated video room link).
- **Appointment Lifecycle Management:** View appointment history, reschedule visits to another slot with zero penalty, or cancel appointments.
- **Digital Appointment Slip:** View and print verified appointment confirmation slips.
- **Prescription Records:** Read diagnoses and prescription notes added by doctors after consultation.

### 2. Doctor Module
- **Doctor Registration & Login:** Register medical credentials, license details, degrees, experience, and consultation fees.
- **Doctor Profile Management:** Edit clinical bio, clinic address, phone, and specialization.
- **Working Hours & Availability Slots:** Configure weekly recurring shift windows (day of week, start time, end time, and slot duration: 15, 20, 30, 45, 60 minutes).
- **Consultation Management:** View today's patient schedule, review pending booking requests with one-click **Accept** or **Reject** actions.
- **Clinical Prescriptions:** Record diagnosis notes, medication dosages, and follow-up guidance upon completing a consultation.

### 3. Appointment Module & Double-Booking Prevention
- **Dynamic Slot Generation:** When a patient chooses a date, MediSync queries the doctor's weekly availability window and generates time intervals.
- **Zero Double-Booking Guarantee:** The database queries existing active appointments (`Pending`, `Confirmed`) for that doctor on that date. Already-booked slots are disabled in the UI and strictly rejected at the backend level if a concurrent booking is attempted.
- **Booking Reference:** Generates unique tracking codes (e.g., `MS-2026-1001`).

### 4. Notification Module
- **Automated In-App Alerts:** Real-time dashboard notifications for patients and doctors upon booking, acceptance, rescheduling, cancellation, and prescription generation.
- **Unread Badge Counters:** Visual badge indicators in dashboards.

### 5. Admin Module
- **Administrative Control Center:** Global statistics (total patients, verified doctors, total appointments, pending approvals).
- **Doctor Management:** Verify and approve doctor accounts, toggle active/inactive status, or delete accounts.
- **Patient Directory:** Monitor patient registrations, contact details, and booking volume.
- **System-Wide Appointments:** View, filter, confirm, or cancel bookings across all doctors and patients.
- **Feedback & Inquiries Audit:** Review messages submitted through the Contact Us form.

---

## 🗄️ Database Architecture & Relationships

Database Name: `medisync` (MySQL InnoDB engine with UTF-8 encoding).

```
                      +-------------------+
                      |       admin       |
                      +-------------------+
                      | id (PK)           |
                      | username, email   |
                      | password_hash     |
                      +-------------------+

   +-------------------+                     +-------------------+
   |     patients      |                     |      doctors      |
   +-------------------+                     +-------------------+
   | id (PK)           |                     | id (PK)           |
   | full_name, email  |                     | full_name, email  |
   | password_hash     |                     | password_hash     |
   | phone, gender     |                     | specialization    |
   | date_of_birth     |                     | consultation_fee  |
   | blood_group       |                     | hospital_clinic   |
   | address           |                     | is_approved       |
   +---------+---------+                     +-----+-------+-----+
             |                                     |       |
             | 1                                 1 |       | 1
             |         +-------------------+       |       |
             +--------<|   appointments    |>------+       |
             |       N +-------------------+     N         |
             |         | id (PK)           |               |
             |         | appointment_number|               |
             |         | patient_id (FK)   |               |
             |         | doctor_id (FK)    |               |
             |         | appointment_date  |               |
             |         | appointment_time  |               |
             |         | consultation_type |               |
             |         | status            |               |
             |         | prescription_notes|               |
             |         +-------------------+               |
             |                                             |
             |                                             | N
             |                                   +---------+---------+
             |                                   |   availability    |
             |                                   +-------------------+
             |                                   | id (PK)           |
             |                                   | doctor_id (FK)    |
             |                                   | day_of_week       |
             |                                   | start_time        |
             |                                   | end_time          |
             |                                   | slot_duration     |
             |                                   +-------------------+
             |
             | N
   +---------+---------+
   |   notifications   |
   +-------------------+
   | id (PK)           |
   | user_type, user_id|
   | title, message    |
   | is_read           |
   +-------------------+
```

---

## 📂 Project Directory Structure

```
medisync/
├── app.py                     # Main Flask web application & routes
├── config.py                  # App configuration & DB connection parameters
├── database.py                # Dual MySQL & SQLite storage manager with auto-seeding
├── run.py                     # Convenient one-click application runner
├── requirements.txt           # Python package requirements
├── schema_mysql.sql           # MySQL database schema definition
├── seed_data.sql              # Preloaded sample doctors, patients, and schedules
├── medisync_full_setup.sql    # Combined single-file schema + seed data for phpMyAdmin
├── schema_sqlite.sql          # SQLite schema for zero-config mode
├── static/
│   ├── css/
│   │   ├── style.css          # Color scheme (white, light blue, teal), navbar, footer
│   │   ├── dashboard.css      # Sidebar, doctor cards, slot pills, appointment slips
│   │   └── responsive.css     # Mobile and tablet media queries
│   ├── js/
│   │   ├── main.js            # Navbar toggle, user dropdowns, modals
│   │   ├── booking.js         # Dynamic slot picker & double-booking prevention
│   │   ├── dashboard.js       # Reschedule & doctor status updates
│   │   └── search.js          # Live doctor filtering and sorting
│   └── images/
│       ├── logo.svg           # MediSync vector brand logo
│       ├── hero-illustration.svg # Medical scheduling illustration
│       └── avatars/           # SVG profile pictures for doctors & patients
└── templates/
    ├── base.html              # Base HTML template with navbar and footer
    ├── index.html             # Healthcare landing page
    ├── about.html             # About Us page
    ├── contact.html           # Contact Us with functional inquiry form & FAQs
    ├── auth/
    │   ├── patient_login.html
    │   ├── patient_register.html
    │   ├── doctor_login.html
    │   ├── doctor_register.html
    │   └── admin_login.html
    ├── patient/
    │   ├── dashboard.html     # Patient overview, health cards, next visit
    │   ├── search_doctors.html# Doctor search with live filters
    │   ├── doctor_profile.html# Detailed bio & working hours
    │   ├── book_appointment.html # Interactive booking wizard
    │   └── my_appointments.html  # Appointment history, slip, cancel & reschedule
    ├── doctor/
    │   ├── dashboard.html     # Today's patients, pending requests
    │   ├── appointments.html  # Full appointment list with prescriptions
    │   ├── availability.html  # Working days & time slots manager
    │   └── profile.html       # Edit doctor credentials & clinic details
    └── admin/
        ├── dashboard.html     # Central system metrics & inquiries
        ├── doctors.html       # Doctor verification & approvals
        ├── patients.html      # Registered patient directory
        └── appointments.html  # All system appointments
```

---

## 🚀 Step-by-Step Setup & Running Guide (in VS Code)

### Prerequisites
- Python 3.9+ installed on your system.
- Optional: MySQL (XAMPP / WampServer / MySQL Server).
  *(Note: MediSync includes an automatic zero-config engine. If MySQL is not running, it initializes a local database out-of-the-box so you can start testing immediately!)*

---

### Step 1: Open the Project in VS Code
1. Launch **Visual Studio Code**.
2. Go to **File -> Open Folder...** and select:
   ```
   C:\Users\luksh\.gemini\antigravity\scratch\medisync
   ```

---

### Step 2: Set Up Python Virtual Environment (Optional but Recommended)
Open the integrated VS Code terminal (`Ctrl + ~` or **Terminal -> New Terminal**) and execute:
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Activate on Windows Command Prompt:
.\venv\Scripts\activate.bat
```

Install project dependencies:
```bash
pip install -r requirements.txt
```

---

### Step 3: MySQL Database Setup (Recommended for Presentation)

#### Using XAMPP / phpMyAdmin:
1. Start the **Apache** and **MySQL** services in the **XAMPP Control Panel**.
2. Open your web browser and navigate to: `http://localhost/phpmyadmin/`
3. Click on the **Import** tab at the top.
4. Click **Choose File** and select `medisync_full_setup.sql` from the project directory.
5. Click **Import** at the bottom.
6. The database `medisync` will be created with all tables and pre-loaded sample records!

#### Using MySQL Command Line:
```bash
mysql -u root -p < medisync_full_setup.sql
```

*(Note: MySQL configuration parameters can be adjusted in `config.py` if your MySQL server uses a custom password or port).*

---

### Step 4: Run the Application
In your VS Code terminal, run:
```bash
python run.py
```
Or:
```bash
python app.py
```

You will see:
```
======================================================================
  🏥 MediSync – Smart Healthcare Appointment System
  🎓 B.Tech Data Science Capstone Project
======================================================================
  [Database Status]: Active Storage -> MYSQL
  🚀 Starting MediSync Web Application on http://127.0.0.1:5000 ...
```

Open your browser and navigate to:
👉 **`http://127.0.0.1:5000`**

---

## 🔑 Pre-Configured Demo Accounts for Testing & Viva

Every login page contains a one-click **"⚡ Auto-Fill Demo"** button for quick evaluator demonstration!

| Portal | Role | Username / Email | Password |
| :--- | :--- | :--- | :--- |
| **Admin Portal** | System Admin | `admin` | `admin123` |
| **Doctor Portal** | Cardiologist | `sarah.jenkins@medisync.com` | `doctor123` |
| **Doctor Portal** | Neurologist | `rajesh.sharma@medisync.com` | `doctor123` |
| **Doctor Portal** | Pediatrician | `priya.nair@medisync.com` | `doctor123` |
| **Patient Portal**| Patient (Aarav) | `aarav.sharma@example.com` | `patient123` |
| **Patient Portal**| Patient (Sneha) | `sneha.patel@example.com` | `patient123` |

---

## 🧪 Demonstration & Testing Workflow

1. **Patient Booking:**
   - Log in as patient (`aarav.sharma@example.com`).
   - Click **"Find & Book Doctor"**, search for "Cardiology" or "Neurology".
   - Select **"Book Slot"** on Dr. Sarah Jenkins.
   - Choose a date (e.g. tomorrow or upcoming Monday/Wednesday/Friday).
   - Notice how available slots load dynamically.
   - Pick a slot pill, select "Online Tele-Consultation", enter symptoms, and click **"Confirm"**.
   - View your digital **Appointment Slip** with reference number and video call link!

2. **Double-Booking Prevention Test:**
   - Try to book that same doctor, date, and time slot again from another tab/browser.
   - Notice that the slot is instantly crossed out and marked **"Booked"**.
   - If submitted directly, the backend returns: *"Double booking prevented! The slot was just reserved by another patient."*

3. **Doctor Consultation & Prescription:**
   - Log in as doctor (`sarah.jenkins@medisync.com`).
   - Open **"Manage Appointments"**.
   - Click **"Complete & Rx"**, enter clinical diagnosis and medication instructions, and save.
   - Log back in as patient to verify the doctor's prescription appears directly on their appointment record!

4. **Rescheduling & Cancellation:**
   - From Patient **"My Appointments"**, click **"Reschedule"**.
   - Pick a new date and slot; the system updates the appointment and notifies both parties.

5. **Admin Monitoring:**
   - Log in as admin (`admin`).
   - Monitor total platform metrics, verify newly registered doctors, and view all system logs.

---

## 🎓 Academic Viva Questions & Concepts Covered

- **Q: How does MediSync prevent double bookings?**
  - **A:** MediSync uses transactional SQL constraints and backend checks that verify if any appointment with `status IN ('Pending', 'Confirmed')` exists for that `doctor_id`, `appointment_date`, and `appointment_time` before committing an insert or update.
- **Q: How are passwords secured?**
  - **A:** Passwords are never stored in plain text; they are hashed using Werkzeug's `scrypt` algorithm with unique salt per user.
- **Q: How does the system handle responsive design?**
  - **A:** CSS3 Flexbox and CSS Grid are combined with media queries (`@media (max-width: 992px)` and `@media (max-width: 768px)`), adapting sidebars, navigation bars, slot pickers, and cards seamlessly for smartphones and laptops.

---

## 📄 License & Credits
Developed for **B.Tech Data Science College Project** (2026). Open source for academic learning and medical informatics research.
