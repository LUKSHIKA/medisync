-- ==============================================================
-- MediSync – Smart Healthcare Appointment System
-- Complete MySQL Setup File (Schema + Seed Data in One File)
-- B.Tech Data Science College Project
-- ==============================================================

-- 1. Create and Select Database
CREATE DATABASE IF NOT EXISTS `medisync` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `medisync`;

-- 2. Drop existing tables if re-importing
DROP TABLE IF EXISTS `notifications`;
DROP TABLE IF EXISTS `appointments`;
DROP TABLE IF EXISTS `availability`;
DROP TABLE IF EXISTS `doctors`;
DROP TABLE IF EXISTS `patients`;
DROP TABLE IF EXISTS `admin`;
DROP TABLE IF EXISTS `contact_inquiries`;

-- 3. Table: Admin
CREATE TABLE `admin` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `role` VARCHAR(20) DEFAULT 'admin',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Table: Patients
CREATE TABLE `patients` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `full_name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `phone` VARCHAR(20) NOT NULL,
    `gender` ENUM('Male', 'Female', 'Other') NOT NULL,
    `date_of_birth` DATE NOT NULL,
    `blood_group` VARCHAR(10) DEFAULT 'Unknown',
    `address` TEXT,
    `emergency_contact` VARCHAR(20),
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Table: Doctors
CREATE TABLE `doctors` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `full_name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `phone` VARCHAR(20) NOT NULL,
    `specialization` VARCHAR(100) NOT NULL,
    `qualification` VARCHAR(100) NOT NULL,
    `experience_years` INT NOT NULL DEFAULT 1,
    `consultation_fee` DECIMAL(10,2) NOT NULL DEFAULT 500.00,
    `hospital_clinic` VARCHAR(150) NOT NULL,
    `address` TEXT,
    `bio` TEXT,
    `profile_image` VARCHAR(255) DEFAULT 'default-doctor.svg',
    `is_approved` BOOLEAN DEFAULT TRUE,
    `status` ENUM('Active', 'Inactive') DEFAULT 'Active',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Table: Availability
CREATE TABLE `availability` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `doctor_id` INT NOT NULL,
    `day_of_week` ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    `start_time` TIME NOT NULL,
    `end_time` TIME NOT NULL,
    `slot_duration_minutes` INT NOT NULL DEFAULT 30,
    `is_active` BOOLEAN DEFAULT TRUE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_avail_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Table: Appointments
CREATE TABLE `appointments` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `appointment_number` VARCHAR(30) NOT NULL UNIQUE,
    `patient_id` INT NOT NULL,
    `doctor_id` INT NOT NULL,
    `appointment_date` DATE NOT NULL,
    `appointment_time` TIME NOT NULL,
    `consultation_type` ENUM('Online', 'Offline') NOT NULL DEFAULT 'Offline',
    `symptoms` TEXT,
    `status` ENUM('Pending', 'Confirmed', 'Completed', 'Cancelled', 'Rescheduled', 'Rejected') NOT NULL DEFAULT 'Pending',
    `rejection_reason` TEXT NULL,
    `prescription_notes` TEXT NULL,
    `meeting_link` VARCHAR(255) NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_apt_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_apt_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`) ON DELETE CASCADE,
    INDEX `idx_doc_date_time` (`doctor_id`, `appointment_date`, `appointment_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Table: Notifications
CREATE TABLE `notifications` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_type` ENUM('patient', 'doctor', 'admin') NOT NULL,
    `user_id` INT NOT NULL,
    `title` VARCHAR(150) NOT NULL,
    `message` TEXT NOT NULL,
    `link` VARCHAR(255) DEFAULT NULL,
    `is_read` BOOLEAN DEFAULT FALSE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_user_notif` (`user_type`, `user_id`, `is_read`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. Table: Contact Inquiries
CREATE TABLE `contact_inquiries` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL,
    `subject` VARCHAR(150) NOT NULL,
    `message` TEXT NOT NULL,
    `status` ENUM('New', 'Replied') DEFAULT 'New',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ==============================================================
-- Initial Seed Data
-- ==============================================================

-- Admin Account (admin / admin123)
INSERT INTO `admin` (`id`, `username`, `email`, `password_hash`, `full_name`, `role`) VALUES
(1, 'admin', 'admin@medisync.com', 'scrypt:32768:8:1$Vf4lsGW1YhhLwJPg$306dd1b04c3ff5d2506607d3455df29f26b50e6db1eb63ebeadd94dab6b63fc4a62868bafc3c629776eab9350a003ee967f5bc498be0f67009ddb7bb5bb85d14', 'Dr. Alok Verma (System Administrator)', 'admin');

-- Doctors (All passwords: doctor123)
INSERT INTO `doctors` (`id`, `full_name`, `email`, `password_hash`, `phone`, `specialization`, `qualification`, `experience_years`, `consultation_fee`, `hospital_clinic`, `address`, `bio`, `profile_image`, `is_approved`, `status`) VALUES
(1, 'Dr. Sarah Jenkins', 'sarah.jenkins@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9811223344', 'Cardiology', 'MBBS, MD, DM (Cardiology), FACC', 12, 800.00, 'Metro Heart & Vascular Institute', 'Sector 62, Noida, NCR', 'Senior Consultant Cardiologist specializing in preventive cardiology, coronary interventions, hypertension management, and heart failure care with over 12 years of clinical excellence.', 'doctor-female-1.svg', 1, 'Active'),
(2, 'Dr. Rajesh Sharma', 'rajesh.sharma@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9822334455', 'Neurology', 'MBBS, MD, DM (Neurology)', 15, 1000.00, 'Apex Institute of Brain & Spine Sciences', 'South Extension II, New Delhi', 'Renowned Neurologist dedicated to managing stroke, epilepsy, severe migraines, neuropathies, and neurodegenerative disorders with advanced evidence-based approaches.', 'doctor-male-1.svg', 1, 'Active'),
(3, 'Dr. Priya Nair', 'priya.nair@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9833445566', 'Pediatrics', 'MBBS, MD (Pediatrics), Fellowship in Neonatology', 8, 600.00, 'Rainbow Children & Infant Wellness Clinic', 'Indiranagar, Bangalore', 'Compassionate pediatrician focusing on newborn intensive care, milestone tracking, childhood vaccinations, adolescent health, and pediatric nutrition guidance.', 'doctor-female-2.svg', 1, 'Active'),
(4, 'Dr. Amit Verma', 'amit.verma@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9844556677', 'Orthopedics', 'MBBS, MS (Orthopedics), MCh (Joint Replacement)', 11, 750.00, 'Care Bone & Joint Hospital', 'Banjara Hills, Hyderabad', 'Expert orthopedic surgeon with deep expertise in arthroscopic sports surgeries, robotic knee/hip replacements, fracture management, and spine rehabilitation.', 'doctor-male-2.svg', 1, 'Active'),
(5, 'Dr. Ananya Sen', 'ananya.sen@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9855667788', 'Dermatology', 'MBBS, MD (Dermatology, Venereology & Leprosy)', 9, 700.00, 'Radiant Aesthetics & Skin Dermatology Clinic', 'Park Street, Kolkata', 'Board-certified dermatologist providing comprehensive clinical treatments for acne, eczema, psoriasis, hair loss, laser therapies, and anti-aging treatments.', 'doctor-female-1.svg', 1, 'Active'),
(6, 'Dr. Vikram Malhotra', 'vikram.malhotra@medisync.com', 'scrypt:32768:8:1$9GDRarUOEmoMx7jc$5d08258cc36fbfe40c8255cf509656f364affc7ab5672c2e4fdc70706d8e3a1995976081253c0e2b38b321ca9a37de6524e6b7f5624afe62405a21b75988285e', '+91 9866778899', 'General Medicine', 'MBBS, MD (General Medicine)', 14, 500.00, 'City Medical Super Speciality Poly-Clinic', 'Andheri West, Mumbai', 'Experienced family physician providing holistic chronic disease management (diabetes, thyroid, dyslipidemia), acute seasonal infections, and preventative health checkups.', 'doctor-male-1.svg', 1, 'Active');

-- Weekly Availability Schedules
INSERT INTO `availability` (`doctor_id`, `day_of_week`, `start_time`, `end_time`, `slot_duration_minutes`, `is_active`) VALUES
(1, 'Monday', '09:00', '13:00', 30, 1),
(1, 'Monday', '14:30', '18:00', 30, 1),
(1, 'Wednesday', '09:00', '13:00', 30, 1),
(1, 'Wednesday', '14:30', '18:00', 30, 1),
(1, 'Friday', '09:00', '13:00', 30, 1),
(1, 'Friday', '14:30', '18:00', 30, 1),
(2, 'Tuesday', '10:00', '14:00', 30, 1),
(2, 'Tuesday', '15:00', '19:00', 30, 1),
(2, 'Thursday', '10:00', '14:00', 30, 1),
(2, 'Thursday', '15:00', '19:00', 30, 1),
(2, 'Saturday', '10:00', '15:00', 30, 1),
(3, 'Monday', '09:30', '13:30', 30, 1),
(3, 'Tuesday', '09:30', '13:30', 30, 1),
(3, 'Thursday', '09:30', '13:30', 30, 1),
(3, 'Thursday', '15:00', '18:00', 30, 1),
(3, 'Saturday', '09:30', '14:00', 30, 1),
(4, 'Monday', '10:00', '14:00', 30, 1),
(4, 'Monday', '16:00', '19:30', 30, 1),
(4, 'Wednesday', '10:00', '14:00', 30, 1),
(4, 'Thursday', '10:00', '14:00', 30, 1),
(4, 'Friday', '10:00', '14:00', 30, 1),
(5, 'Tuesday', '11:00', '16:00', 30, 1),
(5, 'Wednesday', '11:00', '16:00', 30, 1),
(5, 'Friday', '11:00', '16:00', 30, 1),
(5, 'Saturday', '11:00', '17:00', 30, 1),
(6, 'Monday', '08:30', '13:00', 30, 1),
(6, 'Monday', '15:00', '18:30', 30, 1),
(6, 'Tuesday', '08:30', '13:00', 30, 1),
(6, 'Wednesday', '08:30', '13:00', 30, 1),
(6, 'Thursday', '08:30', '13:00', 30, 1),
(6, 'Friday', '08:30', '13:00', 30, 1);

-- Patients (All passwords: patient123)
INSERT INTO `patients` (`id`, `full_name`, `email`, `password_hash`, `phone`, `gender`, `date_of_birth`, `blood_group`, `address`, `emergency_contact`) VALUES
(1, 'Aarav Sharma', 'aarav.sharma@example.com', 'scrypt:32768:8:1$v6DQeYg8vRptuhvj$554a709d2a31d2da76892dc4099b6da2f809d6af8c85b873d6fbde44601412f916fef929672e7143113d4c72e98dc8f30093ad1d996c47c88fe569c0261f6545', '+91 9123456780', 'Male', '1996-04-12', 'B+', 'Flat 402, Sunshine Heights, Dwarka, New Delhi', '+91 9876500001'),
(2, 'Sneha Patel', 'sneha.patel@example.com', 'scrypt:32768:8:1$v6DQeYg8vRptuhvj$554a709d2a31d2da76892dc4099b6da2f809d6af8c85b873d6fbde44601412f916fef929672e7143113d4c72e98dc8f30093ad1d996c47c88fe569c0261f6545', '+91 9123456781', 'Female', '1999-09-25', 'O+', 'Villa 12, Palm Meadows, Whitefield, Bangalore', '+91 9876500002'),
(3, 'Rohan Gupta', 'rohan.gupta@example.com', 'scrypt:32768:8:1$v6DQeYg8vRptuhvj$554a709d2a31d2da76892dc4099b6da2f809d6af8c85b873d6fbde44601412f916fef929672e7143113d4c72e98dc8f30093ad1d996c47c88fe569c0261f6545', '+91 9123456782', 'Male', '1988-12-05', 'A+', 'Plot 88, Jubilee Hills, Hyderabad', '+91 9876500003');

-- Appointments
INSERT INTO `appointments` (`id`, `appointment_number`, `patient_id`, `doctor_id`, `appointment_date`, `appointment_time`, `consultation_type`, `symptoms`, `status`, `rejection_reason`, `prescription_notes`, `meeting_link`) VALUES
(1, 'MS-2026-1001', 1, 1, '2026-11-25', '10:00', 'Offline', 'Experiencing intermittent chest discomfort and breathlessness after mild exercise.', 'Confirmed', NULL, 'Advised ECG and 2D Echocardiogram. Avoid strenuous exertion until evaluation.', NULL),
(2, 'MS-2026-1002', 2, 5, '2026-11-26', '11:30', 'Online', 'Persistent red rash and itchy patches around facial T-zone for the past 2 weeks.', 'Confirmed', NULL, 'Mild Seborrheic Dermatitis suspected. Recommended topical soothing cream and gentle cleanser.', 'https://meet.medisync.health/room-ms-2026-1002'),
(3, 'MS-2026-1003', 3, 4, '2026-11-27', '16:30', 'Offline', 'Acute right knee pain after playing badminton; swelling noted.', 'Pending', NULL, NULL, NULL),
(4, 'MS-2026-1004', 1, 6, '2026-11-21', '09:00', 'Online', 'Seasonal viral fever, headache, body ache and mild dry cough.', 'Completed', NULL, 'Prescribed Paracetamol 650mg TDS, Vitamin C and plenty of oral fluids. Recovering well.', 'https://meet.medisync.health/room-ms-2026-1004');

-- Notifications
INSERT INTO `notifications` (`user_type`, `user_id`, `title`, `message`, `link`, `is_read`) VALUES
('patient', 1, 'Appointment Confirmed', 'Your consultation with Dr. Sarah Jenkins is confirmed for Nov 25, 2026 at 10:00 AM.', '/patient/appointments', 1),
('patient', 2, 'Online Meeting Link Ready', 'Your tele-consultation with Dr. Ananya Sen is confirmed. You can join the room via your dashboard.', '/patient/appointments', 0),
('patient', 3, 'Appointment Request Submitted', 'Your appointment request with Dr. Amit Verma is pending doctor confirmation.', '/patient/appointments', 0),
('doctor', 1, 'New Appointment Booking', 'Aarav Sharma has booked an appointment for Nov 25, 2026 at 10:00 AM.', '/doctor/appointments', 0),
('doctor', 4, 'Pending Appointment Request', 'Rohan Gupta has requested an appointment for Nov 27, 2026 at 04:30 PM. Please review.', '/doctor/appointments', 0),
('admin', 1, 'Welcome to MediSync', 'Welcome to your administrative control center. You have 6 active doctors and 3 registered patients.', '/admin/dashboard', 0);
