-- Resume Analysis Database Schema
-- Run this script to initialize the MySQL database

CREATE DATABASE IF NOT EXISTS resume_analysis;
USE resume_analysis;

-- =====================================================
-- Table 1: Users
-- Stores HR recruiters, hiring managers, and system administrators
-- with role-based access control, authentication credentials, and activity timestamps
-- =====================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role ENUM('admin', 'hiring_manager', 'recruiter') NOT NULL,
    department VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_is_active (is_active)
);

-- =====================================================
-- Table 2: Job_Descriptions
-- Captures job titles, full description text, required skills, 
-- and experience levels submitted by users for candidate matching
-- =====================================================
CREATE TABLE IF NOT EXISTS job_descriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    job_role VARCHAR(255) NOT NULL,
    job_title VARCHAR(255) NOT NULL,
    description LONGTEXT NOT NULL,
    required_skills JSON NOT NULL,
    preferred_skills JSON,
    other_requirements JSON,
    experience_level VARCHAR(50),
    min_experience_years INT,
    max_experience_years INT,
    department VARCHAR(255),
    location VARCHAR(255),
    employment_type ENUM('full_time', 'part_time', 'contract', 'internship') DEFAULT 'full_time',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_jd_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_job_title (job_title),
    INDEX idx_job_role (job_role),
    INDEX idx_user_id (user_id),
    INDEX idx_is_active (is_active),
    INDEX idx_created_at (created_at DESC)
);

-- =====================================================
-- Table 3: Resume_Dataset
-- Stores metadata and raw extracted text of all uploaded resume files,
-- tracking file format, upload time, and parse status
-- =====================================================
CREATE TABLE IF NOT EXISTS resume_dataset (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500),
    file_format VARCHAR(50) NOT NULL,
    file_size_bytes INT,
    uploaded_by INT NOT NULL,
    raw_text LONGTEXT NOT NULL,
    parse_status ENUM('pending', 'parsed', 'failed', 'error') DEFAULT 'pending',
    parsing_error_message TEXT,
    extraction_metadata JSON,
    upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parsed_timestamp TIMESTAMP NULL,
    INDEX idx_uploaded_by (uploaded_by),
    INDEX idx_parse_status (parse_status),
    INDEX idx_upload_timestamp (upload_timestamp DESC),
    CONSTRAINT fk_resume_user FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE SET NULL
);

-- =====================================================
-- Table 4: Candidate_Profiles
-- Contains structured candidate data extracted from resumes including name, email, skills (JSON),
-- experience years, education, and certifications
-- =====================================================
CREATE TABLE IF NOT EXISTS candidate_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resume_id INT NOT NULL UNIQUE,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    current_role VARCHAR(255),
    current_company VARCHAR(255),
    location VARCHAR(255),
    skills JSON NOT NULL,
    technical_skills JSON,
    soft_skills JSON,
    experience_years DECIMAL(5, 2),
    education JSON NOT NULL,
    certifications JSON,
    summary TEXT,
    github_url VARCHAR(500),
    linkedin_url VARCHAR(500),
    portfolio_url VARCHAR(500),
    profile_extraction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_resume_id (resume_id),
    INDEX idx_email (email),
    INDEX idx_experience_years (experience_years),
    INDEX idx_first_name (first_name),
    INDEX idx_last_name (last_name),
    CONSTRAINT fk_candidate_resume FOREIGN KEY (resume_id) REFERENCES resume_dataset(id) ON DELETE CASCADE
);

-- =====================================================
-- Table 5: Evaluation_Results
-- Records all scoring outputs including similarity score, technical score, 
-- soft skills score, overall score, LLM reasoning text, and evaluation timestamp
-- =====================================================
CREATE TABLE IF NOT EXISTS evaluation_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_description_id INT NOT NULL,
    candidate_profile_id INT NOT NULL,
    similarity_score DECIMAL(5, 2),
    technical_score DECIMAL(5, 2),
    soft_skills_score DECIMAL(5, 2),
    experience_score DECIMAL(5, 2),
    education_score DECIMAL(5, 2),
    overall_score DECIMAL(5, 2) NOT NULL,
    llm_reasoning TEXT,
    evaluation_details JSON,
    strengths JSON,
    gaps JSON,
    recommendations JSON,
    evaluated_by INT,
    evaluation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_description_id (job_description_id),
    INDEX idx_candidate_profile_id (candidate_profile_id),
    INDEX idx_overall_score (overall_score DESC),
    INDEX idx_evaluation_timestamp (evaluation_timestamp DESC),
    CONSTRAINT fk_eval_jd FOREIGN KEY (job_description_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
    CONSTRAINT fk_eval_candidate FOREIGN KEY (candidate_profile_id) REFERENCES candidate_profiles(id) ON DELETE CASCADE,
    CONSTRAINT fk_eval_user FOREIGN KEY (evaluated_by) REFERENCES users(id) ON DELETE SET NULL
);

-- =====================================================
-- Table 6: Ranked_Shortlist
-- Maintains the final ranked list of candidates per job description,
-- storing rank position, final composite score, shortlist status, and reasoning summary for export
-- =====================================================
CREATE TABLE IF NOT EXISTS ranked_shortlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_description_id INT NOT NULL,
    candidate_profile_id INT NOT NULL,
    evaluation_result_id INT NOT NULL,
    rank_position INT NOT NULL,
    final_composite_score DECIMAL(5, 2) NOT NULL,
    shortlist_status ENUM('shortlisted', 'not_shortlisted', 'rejected', 'pending_review') DEFAULT 'pending_review',
    reasoning_summary TEXT,
    reviewer_notes TEXT,
    reviewed_by INT,
    review_timestamp TIMESTAMP NULL,
    export_status ENUM('pending', 'exported', 'archived') DEFAULT 'pending',
    export_timestamp TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_job_candidate (job_description_id, candidate_profile_id),
    INDEX idx_job_description_id (job_description_id),
    INDEX idx_candidate_profile_id (candidate_profile_id),
    INDEX idx_rank_position (rank_position),
    INDEX idx_final_composite_score (final_composite_score DESC),
    INDEX idx_shortlist_status (shortlist_status),
    INDEX idx_review_timestamp (review_timestamp DESC),
    CONSTRAINT fk_shortlist_jd FOREIGN KEY (job_description_id) REFERENCES job_descriptions(id) ON DELETE CASCADE,
    CONSTRAINT fk_shortlist_candidate FOREIGN KEY (candidate_profile_id) REFERENCES candidate_profiles(id) ON DELETE CASCADE,
    CONSTRAINT fk_shortlist_eval FOREIGN KEY (evaluation_result_id) REFERENCES evaluation_results(id) ON DELETE CASCADE,
    CONSTRAINT fk_shortlist_user FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL
);
