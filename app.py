"""
==============================================================
MediSync – Smart Healthcare Appointment System
Full-Stack Flask Web Application
B.Tech Data Science College Project
==============================================================
"""

import os
import random
import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
import database

# Initialize Flask Application
app = Flask(__name__)
app.config.from_object(Config)

# Ensure database tables and initial seed data are initialized
with app.app_context():
    database.init_db()


# ==============================================================
# Helper & Authentication Decorators
# ==============================================================

def login_required(role=None):
    """
    Decorator to restrict view access to authenticated users.
    Optional 'role' parameter: 'patient', 'doctor', or 'admin'.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                if role == 'doctor':
                    return redirect(url_for('doctor_login'))
                elif role == 'admin':
                    return redirect(url_for('admin_login'))
                return redirect(url_for('patient_login'))
            
            if role and session.get('role') != role:
                flash("Access denied: You do not have permission for this portal.", "danger")
                if session.get('role') == 'doctor':
                    return redirect(url_for('doctor_dashboard'))
                elif session.get('role') == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('patient_dashboard'))
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def create_notification(user_type, user_id, title, message, link=None):
    """
    Utility helper to insert a dashboard notification into the database.
    """
    try:
        database.execute_db(
            """INSERT INTO notifications (user_type, user_id, title, message, link, is_read) 
               VALUES (%s, %s, %s, %s, %s, 0)""",
            (user_type, user_id, title, message, link)
        )
    except Exception as e:
        app.logger.error(f"Error creating notification: {e}")


# ==============================================================
# Public Website Routes
# ==============================================================

@app.route('/')
def index():
    """
    Landing / Home Page with hero section, quick search, featured doctors,
    specializations, and statistics.
    """
    featured_doctors = database.query_db(
        """SELECT id, full_name, specialization, qualification, experience_years, 
                  consultation_fee, hospital_clinic, address, profile_image 
           FROM doctors 
           WHERE is_approved = 1 AND status = 'Active' 
           ORDER BY experience_years DESC LIMIT 6"""
    )
    return render_template('index.html', featured_doctors=featured_doctors)


@app.route('/about')
def about():
    """
    About Us page explaining project objectives, healthcare mission, and architecture.
    """
    return render_template('about.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """
    Contact Us page with contact form, hospital address, 24/7 hotline, and FAQs.
    """
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not name or not email or not subject or not message:
            flash("Please fill out all contact form fields.", "warning")
            return redirect(url_for('contact'))

        database.execute_db(
            "INSERT INTO contact_inquiries (name, email, subject, message, status) VALUES (%s, %s, %s, %s, 'New')",
            (name, email, subject, message)
        )
        flash("Thank you! Your message has been received. Our medical support team will reach out soon.", "success")
        return redirect(url_for('contact'))

    return render_template('contact.html')


@app.route('/search-doctors')
def search_doctors():
    """
    Doctor search page with specialization filters, name lookup, and interactive cards.
    """
    query_str = request.args.get('q', '').strip()
    specialization = request.args.get('specialization', '').strip()

    # Query all active doctors
    doctors = database.query_db(
        """SELECT id, full_name, specialization, qualification, experience_years, 
                  consultation_fee, hospital_clinic, address, bio, profile_image 
           FROM doctors 
           WHERE is_approved = 1 AND status = 'Active' 
           ORDER BY experience_years DESC"""
    )

    # Distinct specializations for filter dropdown
    spec_rows = database.query_db(
        "SELECT DISTINCT specialization FROM doctors WHERE is_approved = 1 AND status = 'Active' ORDER BY specialization ASC"
    )
    specializations = [r['specialization'] for r in spec_rows]

    return render_template(
        'patient/search_doctors.html',
        doctors=doctors,
        specializations=specializations
    )


@app.route('/doctor-profile/<int:doctor_id>')
def doctor_profile(doctor_id):
    """
    Detailed Doctor Profile showing bio, qualifications, clinic location,
    fees, and recurring weekly availability schedule.
    """
    doctor = database.query_db(
        "SELECT * FROM doctors WHERE id = %s AND is_approved = 1",
        (doctor_id,), one=True
    )
    if not doctor:
        flash("Doctor profile not found.", "warning")
        return redirect(url_for('search_doctors'))

    # Fetch doctor's availability schedules
    schedules = database.query_db(
        "SELECT * FROM availability WHERE doctor_id = %s AND is_active = 1 ORDER BY id ASC",
        (doctor_id,)
    )

    return render_template('patient/doctor_profile.html', doctor=doctor, schedules=schedules)


# ==============================================================
# Patient Authentication & Portal Routes
# ==============================================================

@app.route('/patient/login', methods=['GET', 'POST'])
def patient_login():
    """Patient login view."""
    if 'user_id' in session and session.get('role') == 'patient':
        return redirect(url_for('patient_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash("Please enter both email and password.", "warning")
            return render_template('auth/patient_login.html')

        patient = database.query_db(
            "SELECT * FROM patients WHERE email = %s",
            (email,), one=True
        )

        if patient and check_password_hash(patient['password_hash'], password):
            session.clear()
            session['user_id'] = patient['id']
            session['role'] = 'patient'
            session['user_name'] = patient['full_name']
            session['user_email'] = patient['email']
            flash(f"Welcome back, {patient['full_name']}!", "success")
            return redirect(url_for('patient_dashboard'))
        else:
            flash("Invalid email or password. Please try again.", "danger")

    return render_template('auth/patient_login.html')


@app.route('/patient/register', methods=['GET', 'POST'])
def patient_register():
    """Patient registration view."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        phone = request.form.get('phone', '').strip()
        gender = request.form.get('gender', '').strip()
        date_of_birth = request.form.get('date_of_birth', '').strip()
        blood_group = request.form.get('blood_group', 'Unknown').strip()
        address = request.form.get('address', '').strip()
        emergency_contact = request.form.get('emergency_contact', '').strip()

        if not full_name or not email or not password or not phone or not date_of_birth or not gender:
            flash("Please fill in all required fields.", "warning")
            return render_template('auth/patient_register.html')

        # Check existing email
        existing = database.query_db("SELECT id FROM patients WHERE email = %s", (email,), one=True)
        if existing:
            flash("An account with this email address already exists. Please log in.", "warning")
            return redirect(url_for('patient_login'))

        hashed_pw = generate_password_hash(password)
        new_id = database.execute_db(
            """INSERT INTO patients (full_name, email, password_hash, phone, gender, 
                                     date_of_birth, blood_group, address, emergency_contact) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (full_name, email, hashed_pw, phone, gender, date_of_birth, blood_group, address, emergency_contact)
        )

        # Create welcome notification
        create_notification(
            'patient', new_id, 'Welcome to MediSync',
            'Your patient account was successfully created. You can now book healthcare appointments online.',
            '/search-doctors'
        )

        # Auto-login after registration
        session.clear()
        session['user_id'] = new_id
        session['role'] = 'patient'
        session['user_name'] = full_name
        session['user_email'] = email

        flash("Account created successfully! Welcome to MediSync.", "success")
        return redirect(url_for('patient_dashboard'))

    return render_template('auth/patient_register.html')


@app.route('/patient/dashboard')
@login_required(role='patient')
def patient_dashboard():
    """
    Patient Dashboard showing overview statistics, next upcoming appointment,
    recent bookings, and notification alerts.
    """
    patient_id = session['user_id']
    patient = database.query_db("SELECT * FROM patients WHERE id = %s", (patient_id,), one=True)

    # Next scheduled appointment
    next_appointment = database.query_db(
        """SELECT a.*, d.full_name as doctor_name, d.specialization, d.hospital_clinic, 
                  d.address as doctor_address, d.profile_image as doctor_image
           FROM appointments a
           JOIN doctors d ON a.doctor_id = d.id
           WHERE a.patient_id = %s AND a.status IN ('Confirmed', 'Pending') 
                 AND a.appointment_date >= CURRENT_DATE
           ORDER BY a.appointment_date ASC, a.appointment_time ASC LIMIT 1""",
        (patient_id,), one=True
    )

    # Summary Statistics
    total_appointments = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s", (patient_id,), one=True
    )['c']
    
    upcoming_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s AND status IN ('Confirmed', 'Pending') AND appointment_date >= CURRENT_DATE",
        (patient_id,), one=True
    )['c']

    completed_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s AND status = 'Completed'",
        (patient_id,), one=True
    )['c']

    unread_notifications = database.query_db(
        "SELECT COUNT(*) as c FROM notifications WHERE user_type = 'patient' AND user_id = %s AND is_read = 0",
        (patient_id,), one=True
    )['c']

    stats = {
        'total': total_appointments,
        'upcoming': upcoming_count,
        'completed': completed_count,
        'unread_notifications': unread_notifications
    }

    # Recent 5 appointments
    recent_appointments = database.query_db(
        """SELECT a.*, d.full_name as doctor_name, d.specialization 
           FROM appointments a
           JOIN doctors d ON a.doctor_id = d.id
           WHERE a.patient_id = %s
           ORDER BY a.created_at DESC LIMIT 5""",
        (patient_id,)
    )

    # Notifications feed
    notifications = database.query_db(
        "SELECT * FROM notifications WHERE user_type = 'patient' AND user_id = %s ORDER BY created_at DESC LIMIT 6",
        (patient_id,)
    )

    return render_template(
        'patient/dashboard.html',
        patient=patient,
        next_appointment=next_appointment,
        stats=stats,
        recent_appointments=recent_appointments,
        notifications=notifications
    )


@app.route('/patient/appointments')
@login_required(role='patient')
def patient_appointments():
    """
    Patient appointment history with filter tabs (All, Upcoming, Completed, Cancelled).
    """
    patient_id = session['user_id']
    filter_type = request.args.get('filter', '').strip().lower()

    base_query = """
        SELECT a.*, d.full_name as doctor_name, d.specialization, d.hospital_clinic, 
               d.address as doctor_address, d.profile_image as doctor_image, d.consultation_fee
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.patient_id = %s
    """
    args = [patient_id]

    if filter_type == 'upcoming':
        base_query += " AND a.status IN ('Confirmed', 'Pending') AND a.appointment_date >= CURRENT_DATE"
    elif filter_type == 'completed':
        base_query += " AND a.status = 'Completed'"
    elif filter_type == 'cancelled':
        base_query += " AND a.status IN ('Cancelled', 'Rejected')"

    base_query += " ORDER BY a.appointment_date DESC, a.appointment_time DESC"
    appointments = database.query_db(base_query, tuple(args))

    # Tab counts
    counts = {
        'all': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s", (patient_id,), one=True)['c'],
        'upcoming': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s AND status IN ('Confirmed', 'Pending') AND appointment_date >= CURRENT_DATE", (patient_id,), one=True)['c'],
        'completed': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s AND status = 'Completed'", (patient_id,), one=True)['c'],
        'cancelled': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE patient_id = %s AND status IN ('Cancelled', 'Rejected')", (patient_id,), one=True)['c']
    }

    return render_template(
        'patient/my_appointments.html',
        appointments=appointments,
        counts=counts,
        current_filter=filter_type
    )


@app.route('/book-appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required(role='patient')
def book_appointment(doctor_id):
    """
    Interactive appointment booking wizard with double-booking prevention,
    slot validation, online/offline consultation mode, and instant slip generation.
    """
    doctor = database.query_db(
        "SELECT * FROM doctors WHERE id = %s AND is_approved = 1 AND status = 'Active'",
        (doctor_id,), one=True
    )
    if not doctor:
        flash("The selected doctor is currently unavailable for bookings.", "warning")
        return redirect(url_for('search_doctors'))

    # Get doctor's available days
    schedules = database.query_db(
        "SELECT DISTINCT day_of_week FROM availability WHERE doctor_id = %s AND is_active = 1",
        (doctor_id,)
    )
    available_days = [s['day_of_week'] for s in schedules]
    available_days_str = ", ".join(available_days)

    if request.method == 'POST':
        patient_id = session['user_id']
        appointment_date = request.form.get('appointment_date', '').strip()
        appointment_time = request.form.get('appointment_time', '').strip()
        consultation_type = request.form.get('consultation_type', 'Offline').strip()
        symptoms = request.form.get('symptoms', '').strip()

        if not appointment_date or not appointment_time:
            flash("Please choose both an appointment date and an available time slot.", "warning")
            return redirect(url_for('book_appointment', doctor_id=doctor_id))

        # Check date not in the past
        try:
            booking_dt = datetime.datetime.strptime(appointment_date, '%Y-%m-%d').date()
            if booking_dt < datetime.date.today():
                flash("Cannot book an appointment for a past date.", "danger")
                return redirect(url_for('book_appointment', doctor_id=doctor_id))
        except ValueError:
            flash("Invalid date format selected.", "danger")
            return redirect(url_for('book_appointment', doctor_id=doctor_id))

        # ==============================================================
        # DOUBLE-BOOKING PREVENTION CHECK (Zero-Double-Booking Guarantee)
        # ==============================================================
        conflict = database.query_db(
            """SELECT id FROM appointments 
               WHERE doctor_id = %s AND appointment_date = %s AND appointment_time = %s 
                     AND status IN ('Pending', 'Confirmed')""",
            (doctor_id, appointment_date, appointment_time),
            one=True
        )

        if conflict:
            flash(
                f"Double booking prevented! The slot {appointment_time} on {appointment_date} "
                f"was just reserved by another patient. Please choose another time slot.",
                "danger"
            )
            return redirect(url_for('book_appointment', doctor_id=doctor_id))

        # Generate unique human-readable appointment number: e.g. MS-2026-XXXX
        rand_num = random.randint(1000, 9999)
        apt_number = f"MS-{booking_dt.year}-{rand_num}"

        # If Online consultation, generate tele-health room URL
        meeting_link = None
        if consultation_type == 'Online':
            meeting_link = f"https://meet.medisync.health/room-{apt_number.lower()}"

        # Insert appointment (default status: Confirmed)
        database.execute_db(
            """INSERT INTO appointments 
               (appointment_number, patient_id, doctor_id, appointment_date, appointment_time, 
                consultation_type, symptoms, status, meeting_link) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, 'Confirmed', %s)""",
            (apt_number, patient_id, doctor_id, appointment_date, appointment_time, 
             consultation_type, symptoms, meeting_link)
        )

        # Notify Patient
        create_notification(
            'patient', patient_id, 'Appointment Confirmed',
            f'Your {consultation_type} consultation with {doctor["full_name"]} on {appointment_date} at {appointment_time} is confirmed. Ref: {apt_number}',
            '/patient/appointments'
        )

        # Notify Doctor
        patient_name = session.get('user_name', 'A patient')
        create_notification(
            'doctor', doctor_id, 'New Patient Appointment',
            f'{patient_name} has booked an appointment for {appointment_date} at {appointment_time}. Booking ID: {apt_number}',
            '/doctor/appointments'
        )

        flash(f"Appointment booked successfully! Your reference number is {apt_number}.", "success")
        return redirect(url_for('patient_appointments'))

    return render_template(
        'patient/book_appointment.html',
        doctor=doctor,
        available_days_str=available_days_str
    )


@app.route('/patient/cancel-appointment', methods=['POST'])
@login_required(role='patient')
def cancel_appointment():
    """Cancel patient appointment and release the slot."""
    patient_id = session['user_id']
    appointment_id = request.form.get('appointment_id')
    reason = request.form.get('reason', 'Cancelled by patient').strip()

    apt = database.query_db(
        "SELECT a.*, d.full_name as doctor_name FROM appointments a JOIN doctors d ON a.doctor_id = d.id WHERE a.id = %s AND a.patient_id = %s",
        (appointment_id, patient_id), one=True
    )

    if not apt:
        flash("Appointment not found or unauthorized.", "danger")
        return redirect(url_for('patient_appointments'))

    database.execute_db(
        "UPDATE appointments SET status = 'Cancelled', rejection_reason = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
        (f"Patient reason: {reason}", appointment_id)
    )

    # Notify doctor
    create_notification(
        'doctor', apt['doctor_id'], 'Appointment Cancelled',
        f'Appointment {apt["appointment_number"]} scheduled for {apt["appointment_date"]} at {apt["appointment_time"]} was cancelled by the patient.',
        '/doctor/appointments'
    )

    flash(f"Appointment {apt['appointment_number']} has been cancelled.", "info")
    return redirect(url_for('patient_appointments'))


@app.route('/patient/reschedule-appointment', methods=['POST'])
@login_required(role='patient')
def reschedule_appointment():
    """Reschedule an existing appointment to a new date and time slot."""
    patient_id = session['user_id']
    appointment_id = request.form.get('appointment_id')
    new_date = request.form.get('new_date', '').strip()
    new_time = request.form.get('new_time', '').strip()

    apt = database.query_db(
        "SELECT * FROM appointments WHERE id = %s AND patient_id = %s",
        (appointment_id, patient_id), one=True
    )

    if not apt:
        flash("Appointment record not found.", "danger")
        return redirect(url_for('patient_appointments'))

    if not new_date or not new_time:
        flash("Please pick a valid date and available time slot.", "warning")
        return redirect(url_for('patient_appointments'))

    # Verify no conflicting booking
    conflict = database.query_db(
        """SELECT id FROM appointments 
           WHERE doctor_id = %s AND appointment_date = %s AND appointment_time = %s 
                 AND status IN ('Pending', 'Confirmed') AND id != %s""",
        (apt['doctor_id'], new_date, new_time, appointment_id),
        one=True
    )

    if conflict:
        flash("The selected slot is already booked. Please choose another time.", "danger")
        return redirect(url_for('patient_appointments'))

    database.execute_db(
        """UPDATE appointments 
           SET appointment_date = %s, appointment_time = %s, status = 'Confirmed', updated_at = CURRENT_TIMESTAMP 
           WHERE id = %s""",
        (new_date, new_time, appointment_id)
    )

    # Notifications
    create_notification(
        'patient', patient_id, 'Appointment Rescheduled',
        f'Your appointment {apt["appointment_number"]} has been rescheduled to {new_date} at {new_time}.',
        '/patient/appointments'
    )
    create_notification(
        'doctor', apt['doctor_id'], 'Appointment Rescheduled',
        f'Appointment {apt["appointment_number"]} has been moved to {new_date} at {new_time}.',
        '/doctor/appointments'
    )

    flash(f"Appointment {apt['appointment_number']} rescheduled successfully to {new_date} at {new_time}.", "success")
    return redirect(url_for('patient_appointments'))


# ==============================================================
# Doctor Authentication & Portal Routes
# ==============================================================

@app.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    """Doctor login view."""
    if 'user_id' in session and session.get('role') == 'doctor':
        return redirect(url_for('doctor_dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash("Please enter doctor email and password.", "warning")
            return render_template('auth/doctor_login.html')

        doctor = database.query_db(
            "SELECT * FROM doctors WHERE email = %s",
            (email,), one=True
        )

        if doctor and check_password_hash(doctor['password_hash'], password):
            if not doctor['is_approved']:
                flash("Your doctor account is pending administrative approval. Please contact system admin.", "warning")
                return render_template('auth/doctor_login.html')

            if doctor['status'] != 'Active':
                flash("Your doctor account is currently inactive. Please contact administration.", "danger")
                return render_template('auth/doctor_login.html')

            session.clear()
            session['user_id'] = doctor['id']
            session['role'] = 'doctor'
            session['user_name'] = doctor['full_name']
            session['user_email'] = doctor['email']
            session['profile_image'] = doctor['profile_image']
            flash(f"Welcome to your doctor portal, {doctor['full_name']}!", "success")
            return redirect(url_for('doctor_dashboard'))
        else:
            flash("Invalid doctor email or password.", "danger")

    return render_template('auth/doctor_login.html')


@app.route('/doctor/register', methods=['GET', 'POST'])
def doctor_register():
    """Doctor onboarding registration view."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        phone = request.form.get('phone', '').strip()
        specialization = request.form.get('specialization', '').strip()
        qualification = request.form.get('qualification', '').strip()
        experience_years = int(request.form.get('experience_years', 1))
        consultation_fee = float(request.form.get('consultation_fee', 500))
        hospital_clinic = request.form.get('hospital_clinic', '').strip()
        address = request.form.get('address', '').strip()
        bio = request.form.get('bio', '').strip()

        if not full_name or not email or not password or not phone or not specialization or not qualification:
            flash("Please fill in all required doctor fields.", "warning")
            return render_template('auth/doctor_register.html')

        existing = database.query_db("SELECT id FROM doctors WHERE email = %s", (email,), one=True)
        if existing:
            flash("A doctor with this email is already registered.", "warning")
            return redirect(url_for('doctor_login'))

        hashed_pw = generate_password_hash(password)
        new_doc_id = database.execute_db(
            """INSERT INTO doctors 
               (full_name, email, password_hash, phone, specialization, qualification, 
                experience_years, consultation_fee, hospital_clinic, address, bio, 
                profile_image, is_approved, status) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'default-doctor.svg', 1, 'Active')""",
            (full_name, email, hashed_pw, phone, specialization, qualification, 
             experience_years, consultation_fee, hospital_clinic, address, bio)
        )

        # Create standard initial availability windows (Mon, Wed, Fri 09:00 - 13:00)
        for day in ['Monday', 'Wednesday', 'Friday']:
            database.execute_db(
                "INSERT INTO availability (doctor_id, day_of_week, start_time, end_time, slot_duration_minutes, is_active) VALUES (%s, %s, '09:00', '13:00', 30, 1)",
                (new_doc_id, day)
            )

        flash("Doctor registration successful! You can now log in and configure your availability.", "success")
        return redirect(url_for('doctor_login'))

    return render_template('auth/doctor_register.html')


@app.route('/doctor/dashboard')
@login_required(role='doctor')
def doctor_dashboard():
    """
    Doctor Dashboard showing today's schedule, pending appointment requests,
    patient counts, and quick actions.
    """
    doctor_id = session['user_id']
    doctor = database.query_db("SELECT * FROM doctors WHERE id = %s", (doctor_id,), one=True)

    today_str = datetime.date.today().isoformat()

    # Statistics
    today_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND appointment_date = CURRENT_DATE AND status IN ('Confirmed', 'Pending')",
        (doctor_id,), one=True
    )['c']

    pending_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status = 'Pending'",
        (doctor_id,), one=True
    )['c']

    total_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s",
        (doctor_id,), one=True
    )['c']

    completed_count = database.query_db(
        "SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status = 'Completed'",
        (doctor_id,), one=True
    )['c']

    stats = {
        'today': today_count,
        'pending': pending_count,
        'total': total_count,
        'completed': completed_count
    }

    # Today's appointments
    today_appointments = database.query_db(
        """SELECT a.*, p.full_name as patient_name, p.phone as patient_phone, 
                  p.gender as patient_gender, p.blood_group as patient_blood
           FROM appointments a
           JOIN patients p ON a.patient_id = p.id
           WHERE a.doctor_id = %s AND a.appointment_date = CURRENT_DATE
           ORDER BY a.appointment_time ASC""",
        (doctor_id,)
    )

    # Pending appointment requests
    pending_appointments = database.query_db(
        """SELECT a.*, p.full_name as patient_name, p.phone as patient_phone, 
                  p.gender as patient_gender, p.blood_group as patient_blood
           FROM appointments a
           JOIN patients p ON a.patient_id = p.id
           WHERE a.doctor_id = %s AND a.status = 'Pending'
           ORDER BY a.appointment_date ASC, a.appointment_time ASC""",
        (doctor_id,)
    )

    return render_template(
        'doctor/dashboard.html',
        doctor=doctor,
        stats=stats,
        today_appointments=today_appointments,
        pending_appointments=pending_appointments
    )


@app.route('/doctor/appointments')
@login_required(role='doctor')
def doctor_appointments():
    """All appointments for this doctor with status filter."""
    doctor_id = session['user_id']
    doctor = database.query_db("SELECT * FROM doctors WHERE id = %s", (doctor_id,), one=True)
    filter_type = request.args.get('filter', '').strip().lower()

    base_query = """
        SELECT a.*, p.full_name as patient_name, p.phone as patient_phone, 
               p.gender as patient_gender, p.blood_group as patient_blood, p.email as patient_email
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        WHERE a.doctor_id = %s
    """
    args = [doctor_id]

    if filter_type == 'pending':
        base_query += " AND a.status = 'Pending'"
    elif filter_type == 'confirmed':
        base_query += " AND a.status = 'Confirmed'"
    elif filter_type == 'completed':
        base_query += " AND a.status = 'Completed'"
    elif filter_type == 'cancelled':
        base_query += " AND a.status IN ('Cancelled', 'Rejected')"

    base_query += " ORDER BY a.appointment_date DESC, a.appointment_time DESC"
    appointments = database.query_db(base_query, tuple(args))

    counts = {
        'all': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s", (doctor_id,), one=True)['c'],
        'pending': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status = 'Pending'", (doctor_id,), one=True)['c'],
        'confirmed': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status = 'Confirmed'", (doctor_id,), one=True)['c'],
        'completed': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status = 'Completed'", (doctor_id,), one=True)['c'],
        'cancelled': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE doctor_id = %s AND status IN ('Cancelled', 'Rejected')", (doctor_id,), one=True)['c']
    }

    return render_template(
        'doctor/appointments.html',
        doctor=doctor,
        appointments=appointments,
        counts=counts,
        current_filter=filter_type
    )


@app.route('/doctor/update-appointment-status', methods=['POST'])
@login_required(role='doctor')
def doctor_update_status():
    """Doctor actions: Accept, Reject, Complete with Prescription Notes."""
    doctor_id = session['user_id']
    appointment_id = request.form.get('appointment_id')
    action = request.form.get('action')  # 'accept', 'reject', 'complete'

    apt = database.query_db(
        "SELECT a.*, d.full_name as doctor_name FROM appointments a JOIN doctors d ON a.doctor_id = d.id WHERE a.id = %s AND a.doctor_id = %s",
        (appointment_id, doctor_id), one=True
    )

    if not apt:
        flash("Appointment not found or unauthorized.", "danger")
        return redirect(url_for('doctor_appointments'))

    if action == 'accept':
        database.execute_db(
            "UPDATE appointments SET status = 'Confirmed', updated_at = CURRENT_TIMESTAMP WHERE id = %s",
            (appointment_id,)
        )
        create_notification(
            'patient', apt['patient_id'], 'Appointment Accepted',
            f'Dr. {apt["doctor_name"]} has accepted your appointment on {apt["appointment_date"]} at {apt["appointment_time"]}.',
            '/patient/appointments'
        )
        flash(f"Appointment {apt['appointment_number']} accepted.", "success")

    elif action == 'reject':
        reason = request.form.get('reason', 'Doctor unavailable').strip()
        database.execute_db(
            "UPDATE appointments SET status = 'Rejected', rejection_reason = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
            (reason, appointment_id)
        )
        create_notification(
            'patient', apt['patient_id'], 'Appointment Declined',
            f'Your appointment {apt["appointment_number"]} with Dr. {apt["doctor_name"]} was declined. Reason: {reason}',
            '/patient/appointments'
        )
        flash(f"Appointment {apt['appointment_number']} rejected.", "info")

    elif action == 'complete':
        prescription_notes = request.form.get('prescription_notes', '').strip()
        database.execute_db(
            "UPDATE appointments SET status = 'Completed', prescription_notes = %s, updated_at = CURRENT_TIMESTAMP WHERE id = %s",
            (prescription_notes, appointment_id)
        )
        create_notification(
            'patient', apt['patient_id'], 'Prescription & Diagnosis Ready',
            f'Dr. {apt["doctor_name"]} has recorded your consultation notes and prescription for booking {apt["appointment_number"]}.',
            '/patient/appointments'
        )
        flash(f"Consultation {apt['appointment_number']} marked as completed with prescription saved.", "success")

    return redirect(request.referrer or url_for('doctor_appointments'))


@app.route('/doctor/availability')
@login_required(role='doctor')
def doctor_availability():
    """Manage weekly working days and time slots."""
    doctor_id = session['user_id']
    doctor = database.query_db("SELECT * FROM doctors WHERE id = %s", (doctor_id,), one=True)
    schedules = database.query_db(
        "SELECT * FROM availability WHERE doctor_id = %s ORDER BY id ASC",
        (doctor_id,)
    )
    return render_template('doctor/availability.html', doctor=doctor, schedules=schedules)


@app.route('/doctor/add-availability', methods=['POST'])
@login_required(role='doctor')
def doctor_add_availability():
    """Add new day and time window for doctor."""
    doctor_id = session['user_id']
    day_of_week = request.form.get('day_of_week')
    start_time = request.form.get('start_time')
    end_time = request.form.get('end_time')
    slot_duration = int(request.form.get('slot_duration', 30))

    if not day_of_week or not start_time or not end_time:
        flash("Please provide day of week, start time, and end time.", "warning")
        return redirect(url_for('doctor_availability'))

    if start_time >= end_time:
        flash("Shift end time must be later than start time.", "danger")
        return redirect(url_for('doctor_availability'))

    database.execute_db(
        """INSERT INTO availability (doctor_id, day_of_week, start_time, end_time, slot_duration_minutes, is_active) 
           VALUES (%s, %s, %s, %s, %s, 1)""",
        (doctor_id, day_of_week, start_time, end_time, slot_duration)
    )

    flash(f"Added availability for {day_of_week} ({start_time} - {end_time}).", "success")
    return redirect(url_for('doctor_availability'))


@app.route('/doctor/delete-availability', methods=['POST'])
@login_required(role='doctor')
def doctor_delete_availability():
    """Delete an availability slot window."""
    doctor_id = session['user_id']
    avail_id = request.form.get('availability_id')

    database.execute_db(
        "DELETE FROM availability WHERE id = %s AND doctor_id = %s",
        (avail_id, doctor_id)
    )
    flash("Availability schedule deleted.", "info")
    return redirect(url_for('doctor_availability'))


@app.route('/doctor/profile', methods=['GET', 'POST'])
@login_required(role='doctor')
def doctor_profile_edit():
    """Doctor edit profile view."""
    doctor_id = session['user_id']
    doctor = database.query_db("SELECT * FROM doctors WHERE id = %s", (doctor_id,), one=True)

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        specialization = request.form.get('specialization', '').strip()
        qualification = request.form.get('qualification', '').strip()
        experience_years = int(request.form.get('experience_years', doctor['experience_years']))
        consultation_fee = float(request.form.get('consultation_fee', doctor['consultation_fee']))
        hospital_clinic = request.form.get('hospital_clinic', '').strip()
        address = request.form.get('address', '').strip()
        bio = request.form.get('bio', '').strip()

        database.execute_db(
            """UPDATE doctors 
               SET full_name = %s, phone = %s, specialization = %s, qualification = %s, 
                   experience_years = %s, consultation_fee = %s, hospital_clinic = %s, 
                   address = %s, bio = %s 
               WHERE id = %s""",
            (full_name, phone, specialization, qualification, experience_years, 
             consultation_fee, hospital_clinic, address, bio, doctor_id)
        )

        session['user_name'] = full_name
        flash("Your profile details have been updated successfully.", "success")
        return redirect(url_for('doctor_profile_edit'))

    return render_template('doctor/profile.html', doctor=doctor)


# ==============================================================
# Admin Module Routes
# ==============================================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin portal login view."""
    if 'user_id' in session and session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        admin = database.query_db(
            "SELECT * FROM admin WHERE username = %s OR email = %s",
            (username, username), one=True
        )

        if admin and check_password_hash(admin['password_hash'], password):
            session.clear()
            session['user_id'] = admin['id']
            session['role'] = 'admin'
            session['user_name'] = admin['full_name']
            session['user_email'] = admin['email']
            flash(f"Authorized master administrator session: {admin['full_name']}", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid administrator credentials.", "danger")

    return render_template('auth/admin_login.html')


@app.route('/admin/dashboard')
@login_required(role='admin')
def admin_dashboard():
    """Admin Overview with platform metrics and recent activities."""
    total_patients = database.query_db("SELECT COUNT(*) as c FROM patients", one=True)['c']
    total_doctors = database.query_db("SELECT COUNT(*) as c FROM doctors", one=True)['c']
    total_appointments = database.query_db("SELECT COUNT(*) as c FROM appointments", one=True)['c']
    pending_doctors = database.query_db("SELECT COUNT(*) as c FROM doctors WHERE is_approved = 0", one=True)['c']

    stats = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'pending_doctors': pending_doctors
    }

    recent_appointments = database.query_db(
        """SELECT a.*, p.full_name as patient_name, p.phone as patient_phone, 
                  d.full_name as doctor_name, d.specialization 
           FROM appointments a
           JOIN patients p ON a.patient_id = p.id
           JOIN doctors d ON a.doctor_id = d.id
           ORDER BY a.created_at DESC LIMIT 6"""
    )

    inquiries = database.query_db("SELECT * FROM contact_inquiries ORDER BY created_at DESC LIMIT 5")

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        recent_appointments=recent_appointments,
        inquiries=inquiries
    )


@app.route('/admin/doctors')
@login_required(role='admin')
def admin_doctors():
    """Admin doctor management."""
    doctors = database.query_db("SELECT * FROM doctors ORDER BY created_at DESC")
    return render_template('admin/doctors.html', doctors=doctors)


@app.route('/admin/doctor-action', methods=['POST'])
@login_required(role='admin')
def admin_doctor_action():
    """Approve, toggle status, or delete doctor."""
    doctor_id = request.form.get('doctor_id')
    action = request.form.get('action')

    if action == 'approve':
        database.execute_db("UPDATE doctors SET is_approved = 1 WHERE id = %s", (doctor_id,))
        flash("Doctor registration approved and activated.", "success")
    elif action == 'toggle_status':
        doc = database.query_db("SELECT status FROM doctors WHERE id = %s", (doctor_id,), one=True)
        new_status = 'Inactive' if doc['status'] == 'Active' else 'Active'
        database.execute_db("UPDATE doctors SET status = %s WHERE id = %s", (new_status, doctor_id))
        flash(f"Doctor status changed to {new_status}.", "info")
    elif action == 'delete':
        database.execute_db("DELETE FROM doctors WHERE id = %s", (doctor_id,))
        flash("Doctor profile deleted from database.", "warning")

    return redirect(url_for('admin_doctors'))


@app.route('/admin/patients')
@login_required(role='admin')
def admin_patients():
    """Admin patient management."""
    patients = database.query_db(
        """SELECT p.*, COUNT(a.id) as appointment_count 
           FROM patients p 
           LEFT JOIN appointments a ON p.id = a.patient_id 
           GROUP BY p.id 
           ORDER BY p.created_at DESC"""
    )
    return render_template('admin/patients.html', patients=patients)


@app.route('/admin/delete-patient', methods=['POST'])
@login_required(role='admin')
def admin_delete_patient():
    """Delete patient account."""
    patient_id = request.form.get('patient_id')
    database.execute_db("DELETE FROM patients WHERE id = %s", (patient_id,))
    flash("Patient profile deleted.", "info")
    return redirect(url_for('admin_patients'))


@app.route('/admin/appointments')
@login_required(role='admin')
def admin_appointments():
    """Admin view and management of all system appointments."""
    filter_type = request.args.get('filter', '').strip().lower()

    base_query = """
        SELECT a.*, p.full_name as patient_name, p.phone as patient_phone, 
               d.full_name as doctor_name, d.specialization 
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
    """
    args = []

    if filter_type == 'pending':
        base_query += " WHERE a.status = 'Pending'"
    elif filter_type == 'confirmed':
        base_query += " WHERE a.status = 'Confirmed'"
    elif filter_type == 'completed':
        base_query += " WHERE a.status = 'Completed'"
    elif filter_type == 'cancelled':
        base_query += " WHERE a.status IN ('Cancelled', 'Rejected')"

    base_query += " ORDER BY a.appointment_date DESC, a.appointment_time DESC"
    appointments = database.query_db(base_query, tuple(args))

    counts = {
        'all': database.query_db("SELECT COUNT(*) as c FROM appointments", one=True)['c'],
        'pending': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE status = 'Pending'", one=True)['c'],
        'confirmed': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE status = 'Confirmed'", one=True)['c'],
        'completed': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE status = 'Completed'", one=True)['c'],
        'cancelled': database.query_db("SELECT COUNT(*) as c FROM appointments WHERE status IN ('Cancelled', 'Rejected')", one=True)['c']
    }

    return render_template(
        'admin/appointments.html',
        appointments=appointments,
        counts=counts,
        current_filter=filter_type
    )


@app.route('/admin/appointment-action', methods=['POST'])
@login_required(role='admin')
def admin_appointment_action():
    """Admin status override or deletion."""
    appointment_id = request.form.get('appointment_id')
    action = request.form.get('action')

    if action == 'confirm':
        database.execute_db("UPDATE appointments SET status = 'Confirmed', updated_at = CURRENT_TIMESTAMP WHERE id = %s", (appointment_id,))
        flash("Appointment status updated to Confirmed.", "success")
    elif action == 'cancel':
        database.execute_db("UPDATE appointments SET status = 'Cancelled', updated_at = CURRENT_TIMESTAMP WHERE id = %s", (appointment_id,))
        flash("Appointment status updated to Cancelled.", "info")
    elif action == 'delete':
        database.execute_db("DELETE FROM appointments WHERE id = %s", (appointment_id,))
        flash("Appointment permanently deleted.", "warning")

    return redirect(url_for('admin_appointments'))


# ==============================================================
# REST API Endpoints for Dynamic Frontend Interactions
# ==============================================================

@app.route('/api/doctor-slots')
def api_doctor_slots():
    """
    JSON API returning available time slots for a specific doctor and date.
    Prevents double booking by marking already reserved slots as is_booked: true.
    """
    doctor_id = request.args.get('doctor_id')
    date_str = request.args.get('date')

    if not doctor_id or not date_str:
        return jsonify({'success': False, 'message': 'doctor_id and date are required.'}), 400

    try:
        booking_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'success': False, 'message': 'Invalid date format (YYYY-MM-DD expected).'}), 400

    # Get day name in English (Monday, Tuesday, etc.)
    day_name = booking_date.strftime('%A')

    # Get doctor's availability windows on this day
    schedules = database.query_db(
        """SELECT start_time, end_time, slot_duration_minutes 
           FROM availability 
           WHERE doctor_id = %s AND day_of_week = %s AND is_active = 1""",
        (doctor_id, day_name)
    )

    # Get all days the doctor is active for friendly user guidance
    all_days_rows = database.query_db(
        "SELECT DISTINCT day_of_week FROM availability WHERE doctor_id = %s AND is_active = 1",
        (doctor_id,)
    )
    available_days = [r['day_of_week'] for r in all_days_rows]

    if not schedules:
        return jsonify({
            'success': True,
            'day_name': day_name,
            'available_days': available_days,
            'slots': []
        })

    # Fetch currently booked/reserved slots for this doctor on this date
    booked_rows = database.query_db(
        """SELECT appointment_time FROM appointments 
           WHERE doctor_id = %s AND appointment_date = %s 
                 AND status IN ('Pending', 'Confirmed')""",
        (doctor_id, date_str)
    )
    booked_times = set()
    for row in booked_rows:
        t_val = str(row['appointment_time'])
        # Normalize to HH:MM format
        if len(t_val) >= 5:
            booked_times.add(t_val[:5])

    # Generate time slots
    slots = []
    for sched in schedules:
        start_str = str(sched['start_time'])[:5]
        end_str = str(sched['end_time'])[:5]
        duration = int(sched['slot_duration_minutes'])

        curr_time = datetime.datetime.strptime(start_str, '%H:%M')
        end_time = datetime.datetime.strptime(end_str, '%H:%M')

        while curr_time + datetime.timedelta(minutes=duration) <= end_time:
            time_formatted = curr_time.strftime('%H:%M')
            is_booked = time_formatted in booked_times

            slots.append({
                'time': time_formatted,
                'is_booked': is_booked
            })
            curr_time += datetime.timedelta(minutes=duration)

    return jsonify({
        'success': True,
        'day_name': day_name,
        'available_days': available_days,
        'slots': slots
    })


@app.route('/logout')
def logout():
    """Logout current user and clear session."""
    user_name = session.get('user_name', 'User')
    session.clear()
    flash(f"You have been successfully logged out. Goodbye!", "info")
    return redirect(url_for('index'))


# ==============================================================
# Error Handlers
# ==============================================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('base.html', content="""
      <div class="container" style="text-align: center; padding: 5rem 1rem;">
        <h1 style="font-size: 4rem; color: var(--teal-primary);">404</h1>
        <h2>Page Not Found</h2>
        <p style="color: var(--slate-500); margin: 1rem 0 2rem;">The healthcare page you requested does not exist or has been moved.</p>
        <a href="/" class="btn btn-primary">Return to Homepage</a>
      </div>
    """), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('base.html', content="""
      <div class="container" style="text-align: center; padding: 5rem 1rem;">
        <h1 style="font-size: 4rem; color: var(--danger);">500</h1>
        <h2>Internal Server Error</h2>
        <p style="color: var(--slate-500); margin: 1rem 0 2rem;">A temporary server error occurred. Please refresh or try again shortly.</p>
        <a href="/" class="btn btn-primary">Return to Homepage</a>
      </div>
    """), 500


# ==============================================================
# Application Runner
# ==============================================================

if __name__ == '__main__':
    # Running locally in debug mode on port 5000
    print("=" * 65)
    print("  MediSync – Smart Healthcare Appointment System")
    print("  Local Development Server: http://127.0.0.1:5000")
    print("=" * 65)
    app.run(host='127.0.0.1', port=5000, debug=True)
