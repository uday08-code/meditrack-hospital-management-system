-- Seed Data for Hospital Management Database

-- Insert default admin user (password: admin123)
-- Note: Replace password_hash with output from: generate_password_hash('admin123')
INSERT INTO users (email, password_hash, role, is_active) VALUES
('admin@hospital.com', 'pbkdf2:sha256:600000$...', 'admin', TRUE);

-- Insert sample hospital
INSERT INTO hospitals (name, address, phone, is_active) VALUES
('City General Hospital', '123 Medical Center Dr', '555-0100', TRUE),

-- Insert sample staff user (password: staff123)
INSERT INTO users (email, password_hash, role, is_active) VALUES
('doctor@hospital.com', 'pbkdf2:sha256:600000$...', 'staff', TRUE);

-- Insert staff profile linked to user and hospital
INSERT INTO staff (user_id, hospital_id, name, designation, is_active) VALUES
(2, 1, 'Dr. Jane Smith', 'Doctor', TRUE),
(NULL, 1, 'Nurse John Doe', 'Nurse', TRUE);

-- Insert sample patient user (password: patient123)
INSERT INTO users (email, password_hash, role, is_active) VALUES
('patient@email.com', 'pbkdf2:sha256:600000$...', 'patient', TRUE);

-- Insert patient profile
INSERT INTO patients (user_id, name, phone, address) VALUES
(4, 'Alice Patient', '555-1234', '789 Patient Lane');

-- Insert sample appointment
INSERT INTO appointments (patient_id, staff_id, hospital_id, appointment_date, status, notes) VALUES
(1, 1, 1, DATE_ADD(NOW(), INTERVAL 7 DAY), 'scheduled', 'Annual checkup');

-- Insert sample health record
INSERT INTO health_records (patient_id, staff_id, visit_date, diagnosis, prescription, notes) VALUES
(1, 1, CURDATE(), 'Routine checkup - normal', 'None', 'Patient in good health');

-- Note: Actual password hashes should be generated using Werkzeug in Python:
-- from werkzeug.security import generate_password_hash
-- generate_password_hash('admin123')
-- generate_password_hash('staff123')
-- generate_password_hash('patient123')
