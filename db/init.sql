-- Initial schema for DevOps template
-- This file runs once when PostgreSQL container is first created

CREATE TABLE IF NOT EXISTS health_log (
    id SERIAL PRIMARY KEY,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    service VARCHAR(50)
);

INSERT INTO health_log (service) VALUES ('init');
