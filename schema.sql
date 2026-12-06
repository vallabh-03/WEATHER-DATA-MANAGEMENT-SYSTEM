-- Weather Data Management System - Relational Database Schema (MySQL)

CREATE DATABASE IF NOT EXISTS weather_db;
USE weather_db;

CREATE TABLE IF NOT EXISTS User (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'registered_user'
);

CREATE TABLE IF NOT EXISTS Location (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(255) NOT NULL,
    state VARCHAR(255),
    country VARCHAR(255),
    latitude DECIMAL(9, 6),
    longitude DECIMAL(9, 6)
);

CREATE TABLE IF NOT EXISTS Weather_Record (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    temperature DECIMAL(5, 2) NOT NULL,
    humidity DECIMAL(5, 2) NOT NULL,
    wind_speed DECIMAL(6, 2) NOT NULL,
    pressure DECIMAL(7, 2) NOT NULL,
    rainfall DECIMAL(7, 2) DEFAULT 0.00,
    weather_condition VARCHAR(255) NOT NULL,
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Forecast (
    forecast_id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    forecast_date DATE NOT NULL,
    min_temperature DECIMAL(5, 2) NOT NULL,
    max_temperature DECIMAL(5, 2) NOT NULL,
    weather_condition VARCHAR(255) NOT NULL,
    retrieved_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Data_Source_Log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(255) NOT NULL,
    request_status VARCHAR(50) NOT NULL,
    message VARCHAR(500),
    retrieved_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
