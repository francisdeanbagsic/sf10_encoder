CREATE DATABASE IF NOT EXISTS sf10_db;
USE sf10_db;

-- Strands Table (3NF Normalization)
CREATE TABLE IF NOT EXISTS strands (
    strand_id INT AUTO_INCREMENT PRIMARY KEY,
    strand_code VARCHAR(50) UNIQUE NOT NULL,
    strand_name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Subject Masters Table (3NF Normalization - Master data)
CREATE TABLE IF NOT EXISTS subject_masters (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_code VARCHAR(50) UNIQUE NOT NULL,
    subject_name VARCHAR(255) NOT NULL,
    subject_type ENUM('CORE', 'APPLIED', 'SPECIALIZED') NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Curriculum Years Table (3NF Normalization)
CREATE TABLE IF NOT EXISTS curriculum_years (
    curriculum_year_id INT AUTO_INCREMENT PRIMARY KEY,
    year VARCHAR(20) UNIQUE NOT NULL,
    description VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Curriculum Subjects Table (3NF Normalization - Junction table)
CREATE TABLE IF NOT EXISTS curriculum_subjects (
    curriculum_subject_id INT AUTO_INCREMENT PRIMARY KEY,
    curriculum_year_id INT NOT NULL,
    subject_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (curriculum_year_id) REFERENCES curriculum_years(curriculum_year_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subject_masters(subject_id) ON DELETE CASCADE,
    UNIQUE KEY unique_curriculum_subject (curriculum_year_id, subject_id)
);

-- Students Table
CREATE TABLE IF NOT EXISTS students (
    lrn VARCHAR(20) PRIMARY KEY,
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    birth_date DATE,
    sex ENUM('MALE', 'FEMALE'),
    shs_admission_date DATE,
    -- Eligibility
    hs_completer BOOLEAN DEFAULT FALSE,
    hs_gen_ave FLOAT,
    jhs_completer BOOLEAN DEFAULT FALSE,
    jhs_gen_ave FLOAT,
    grad_completion_date DATE,
    prev_school_name VARCHAR(255),
    prev_school_address VARCHAR(255),
    pept_passer BOOLEAN DEFAULT FALSE,
    pept_rating VARCHAR(50),
    als_passer BOOLEAN DEFAULT FALSE,
    als_rating VARCHAR(50),
    others_specify VARCHAR(255),
    exam_assessment_date DATE,
    clc_name_address VARCHAR(255),
    -- Graduation Info
    strand_id INT,
    shs_gen_ave FLOAT,
    awards_honors VARCHAR(255),
    shs_graduation_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (strand_id) REFERENCES strands(strand_id) ON DELETE SET NULL
);

-- Scholastic Records (Semesters)
CREATE TABLE IF NOT EXISTS scholastic_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_lrn VARCHAR(20),
    school_name VARCHAR(255),
    school_id VARCHAR(50),
    grade_level INT,
    school_year VARCHAR(20),
    semester VARCHAR(10),
    strand_id INT,
    section VARCHAR(100),
    semester_gen_ave FLOAT,
    remarks TEXT,
    adviser VARCHAR(100),
    authorized_person VARCHAR(100),
    prepared_by VARCHAR(100),
    certified_by VARCHAR(100),
    date_checked DATE,
    FOREIGN KEY (student_lrn) REFERENCES students(lrn) ON DELETE CASCADE,
    FOREIGN KEY (strand_id) REFERENCES strands(strand_id) ON DELETE SET NULL
);

-- Subjects Table (Referenced by Scholastic Records)
-- Q1/Q2 for Semester 1, Q3/Q4 for Semester 2
CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_id INT,
    subject_id INT NOT NULL,
    sequence INT DEFAULT 0,
    q1_grade FLOAT,
    q2_grade FLOAT,
    q3_grade FLOAT,
    q4_grade FLOAT,
    final_grade FLOAT,
    action_taken VARCHAR(50),
    FOREIGN KEY (record_id) REFERENCES scholastic_records(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subject_masters(subject_id) ON DELETE RESTRICT
);

-- Remedial Classes
CREATE TABLE IF NOT EXISTS remedial_classes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    record_id INT,
    subject_id INT NOT NULL,
    conducted_from DATE,
    conducted_to DATE,
    school_name VARCHAR(255),
    school_id VARCHAR(50),
    sem_final_grade FLOAT,
    remedial_class_mark FLOAT,
    recomputed_final_grade FLOAT,
    action_taken VARCHAR(50),
    FOREIGN KEY (record_id) REFERENCES scholastic_records(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subject_masters(subject_id) ON DELETE RESTRICT
);

-- Form 137 Exports Tracking
CREATE TABLE IF NOT EXISTS form_137_exports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_lrn VARCHAR(20) NOT NULL,
    export_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    export_type VARCHAR(50),
    exported_by VARCHAR(100),
    FOREIGN KEY (student_lrn) REFERENCES students(lrn) ON DELETE CASCADE,
    INDEX idx_export_date (export_date),
    INDEX idx_student_lrn (student_lrn)
);
