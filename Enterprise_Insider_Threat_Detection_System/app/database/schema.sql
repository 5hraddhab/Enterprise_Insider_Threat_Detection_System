CREATE DATABASE IF NOT EXISTS insider_threat;
USE insider_threat;

CREATE TABLE IF NOT EXISTS users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'employee') NOT NULL DEFAULT 'employee',
    department VARCHAR(120),
    status ENUM('active', 'disabled') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_role (role)
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    timestamp DATETIME NOT NULL,
    login_time DATETIME NOT NULL,
    logout_time DATETIME NOT NULL,
    file_access_count INT NOT NULL,
    file_size DOUBLE NOT NULL,
    file_type VARCHAR(32) NOT NULL,
    usb_usage BOOLEAN NOT NULL DEFAULT FALSE,
    failed_logins INT NOT NULL DEFAULT 0,
    location_ip VARCHAR(64) NOT NULL,
    restricted_access_flag BOOLEAN NOT NULL DEFAULT FALSE,
    ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_activity_user_time (user_id, timestamp),
    INDEX idx_activity_flags (restricted_access_flag, usb_usage),
    INDEX idx_activity_ip (location_ip)
);

CREATE TABLE IF NOT EXISTS anomaly_events (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    event_type VARCHAR(80) NOT NULL,
    reason TEXT NOT NULL,
    anomaly_score DOUBLE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
    INDEX idx_anomaly_user_created (user_id, created_at),
    INDEX idx_anomaly_ack_created (acknowledged, created_at)
);

CREATE TABLE IF NOT EXISTS risk_scores (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    risk_score INT NOT NULL,
    risk_level ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL,
    reasons TEXT NOT NULL,
    calculated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_risk_user_time (user_id, calculated_at),
    INDEX idx_risk_level (risk_level)
);

CREATE TABLE IF NOT EXISTS audit_reports (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    report_path VARCHAR(500) NOT NULL,
    generated_by BIGINT NULL,
    generated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_reports_user_time (user_id, generated_at)
);
