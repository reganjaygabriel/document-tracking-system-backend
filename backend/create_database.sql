-- PostgreSQL Database Setup Script
-- Run this in pgAdmin Query Tool or psql

-- Create database (run this as postgres user)
CREATE DATABASE document_tracking
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'English_United States.1252'
    LC_CTYPE = 'English_United States.1252'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

COMMENT ON DATABASE document_tracking
    IS 'Document Tracking System Database';

-- Connect to the database
\c document_tracking

-- Grant privileges (optional, if using different user)
-- GRANT ALL PRIVILEGES ON DATABASE document_tracking TO your_user;

-- Verify connection
SELECT current_database();
