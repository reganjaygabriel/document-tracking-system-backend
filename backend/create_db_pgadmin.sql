-- Run this in pgAdmin Query Tool
-- Step 1: Create the database

CREATE DATABASE "document-tracking-db"
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    CONNECTION LIMIT = -1;

-- After creating the database, Django will create these tables automatically
-- when you run: python manage.py migrate

-- Expected tables after migration:
-- 1. users - Store user accounts
-- 2. documents - Store all uploaded documents
-- 3. document_history - Track all document changes
-- 4. document_shares - Share documents between users
-- Plus Django's built-in tables (auth, sessions, etc.)
