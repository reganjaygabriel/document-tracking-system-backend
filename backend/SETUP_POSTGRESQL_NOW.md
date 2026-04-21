# Setup PostgreSQL - Step by Step

## Your Current Configuration

Your `.env` file is configured to use:
- **Database Name:** `document-tracking-db`
- **User:** `postgres`
- **Password:** `128130090025`
- **Host:** `localhost`
- **Port:** `5432`

## Step 1: Create Database in pgAdmin (2 minutes)

### Option A: Using GUI (Easiest)

1. **Open pgAdmin**
2. **Connect to PostgreSQL Server**
   - Expand "Servers" in left panel
   - Click on "PostgreSQL" (enter your password if asked)
3. **Create Database**
   - Right-click on "Databases"
   - Select "Create" → "Database..."
   - **Database name:** `document-tracking-db` (exactly as shown)
   - **Owner:** `postgres`
   - Click "Save"

### Option B: Using SQL Query

1. **Open pgAdmin**
2. **Right-click on "PostgreSQL"** server
3. **Select "Query Tool"**
4. **Paste this SQL:**
   ```sql
   CREATE DATABASE "document-tracking-db"
       WITH 
       OWNER = postgres
       ENCODING = 'UTF8'
       CONNECTION LIMIT = -1;
   ```
5. **Click Execute (▶️)** or press F5

## Step 2: Verify Database Exists

In pgAdmin, you should now see:
```
Servers
  └── PostgreSQL
      └── Databases
          └── document-tracking-db  ← Should be here!
```

## Step 3: Create Django Tables

Open PowerShell in the `backend` folder:

```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Create migration files
python manage.py makemigrations

# Apply migrations to PostgreSQL
python manage.py migrate
```

This will create these tables in PostgreSQL:

### Main Tables:
1. **users** - User accounts
   - id, username, email, full_name, organization, role, password, etc.

2. **documents** - All uploaded documents
   - id, document_id (UUID), name, file, file_type, file_size
   - status (Pending/Approved/Rejected/In Review)
   - owner_id, uploaded_by, category, tags
   - is_deleted, created_at, updated_at

3. **document_history** - Audit trail
   - id, document_id, action, changed_by
   - old_status, new_status, comment, created_at

4. **document_shares** - Document sharing
   - id, document_id, shared_with, shared_by
   - permission (view/edit), created_at

### Django System Tables:
- django_migrations
- django_session
- django_admin_log
- auth_permission
- auth_group
- etc.

## Step 4: Create Admin User

```bash
python manage.py createsuperuser
```

Follow the prompts:
- Username: (your choice)
- Email: (your email)
- Password: (your password)

## Step 5: Test Connection

```bash
python test_db_connection.py
```

You should see:
```
✅ Connection successful!
   PostgreSQL version: PostgreSQL 16.x...
   Found XX tables:
   - users
   - documents
   - document_history
   - document_shares
   ...
```

## Step 6: Start Server

```bash
python manage.py runserver
```

Visit: http://localhost:8000/api/health/

## View Your Tables in pgAdmin

After migration, view your tables:

1. **Navigate to:**
   ```
   Servers → PostgreSQL → Databases → document-tracking-db 
   → Schemas → public → Tables
   ```

2. **You should see:**
   - api_document (or documents)
   - api_documenthistory
   - api_documentshare
   - api_user (or users)
   - Plus Django tables

3. **View table data:**
   - Right-click on "documents" table
   - Select "View/Edit Data" → "All Rows"

## Troubleshooting

### Error: "password authentication failed"

**Solution 1:** Verify your PostgreSQL password
1. Try logging into pgAdmin with password: `128130090025`
2. If it doesn't work, you need to find your correct password

**Solution 2:** Reset PostgreSQL password
1. Open pgAdmin
2. Right-click on "PostgreSQL" server → Properties
3. Go to "Connection" tab
4. Update password if needed

**Solution 3:** Use a different user
Create a new PostgreSQL user:
```sql
CREATE USER doctrack WITH PASSWORD 'newpassword123';
ALTER USER doctrack CREATEDB;
```

Then update `.env`:
```env
DB_USER=doctrack
DB_PASSWORD=newpassword123
```

### Error: "database does not exist"

Make sure you created the database with the exact name: `document-tracking-db`

Check in pgAdmin:
```sql
SELECT datname FROM pg_database WHERE datname = 'document-tracking-db';
```

### Error: "could not connect to server"

PostgreSQL service is not running:
1. Press `Win + R`
2. Type `services.msc`
3. Find "postgresql-x64-XX"
4. Right-click → Start

### Still having issues?

Use SQLite temporarily:
1. Comment out database settings in `.env`:
   ```env
   # DB_ENGINE=postgresql
   # DB_NAME=document-tracking-db
   # DB_USER=postgres
   # DB_PASSWORD=128130090025
   # DB_HOST=localhost
   # DB_PORT=5432
   ```
2. Run migrations: `python manage.py migrate`
3. This will use SQLite (db.sqlite3 file)

## Document Table Structure

The `documents` table will store:

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| document_id | UUID | Unique identifier |
| name | String | Document name |
| original_filename | String | Original file name |
| file | File | File path |
| file_type | String | PDF, DOCX, etc. |
| file_size | BigInt | Size in bytes |
| mime_type | String | MIME type |
| description | Text | Description |
| status | String | Pending/Approved/Rejected/In Review |
| owner_id | Foreign Key | User who owns it |
| uploaded_by_id | Foreign Key | User who uploaded it |
| category | String | Category |
| tags | JSON | Tags array |
| version | Integer | Version number |
| is_deleted | Boolean | Soft delete flag |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

## Next Steps

1. ✅ Database created in pgAdmin
2. ✅ Tables migrated
3. ✅ Admin user created
4. 🚀 Start uploading documents via API!

## API Endpoints for Documents

Once running, you can:

- **Upload:** `POST /api/documents/`
- **List all:** `GET /api/documents/`
- **Get one:** `GET /api/documents/{id}/`
- **Update:** `PUT /api/documents/{id}/`
- **Delete:** `DELETE /api/documents/{id}/`
- **Update status:** `PATCH /api/documents/{id}/update_status/`
- **Get history:** `GET /api/documents/{id}/history/`
- **Statistics:** `GET /api/documents/statistics/`

See `README.md` for full API documentation.
