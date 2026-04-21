# PostgreSQL Setup Guide

This guide will help you connect your Django backend to PostgreSQL using pgAdmin.

## Prerequisites

- PostgreSQL installed on your system
- pgAdmin installed (usually comes with PostgreSQL)
- Django backend setup complete

## Step 1: Create Database in pgAdmin

1. **Open pgAdmin**
   - Launch pgAdmin from your Start menu

2. **Connect to PostgreSQL Server**
   - Expand "Servers" in the left panel
   - Click on "PostgreSQL" (you may need to enter your password)

3. **Create New Database**
   - Right-click on "Databases"
   - Select "Create" → "Database..."
   - Enter database name: `document_tracking`
   - Click "Save"

## Step 2: Configure Django Settings

1. **Update `.env` file** in the `backend` folder:

```env
SECRET_KEY=django-insecure-change-this-in-production-12345678901234567890
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Database Configuration
DB_ENGINE=postgresql
DB_NAME=document_tracking
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here
DB_HOST=localhost
DB_PORT=5432
```

**Important:** Replace `your_postgres_password_here` with your actual PostgreSQL password!

## Step 3: Run Migrations

Open PowerShell in the `backend` folder and run:

```bash
# Activate virtual environment
venv\Scripts\activate

# Create migration files
python manage.py makemigrations

# Apply migrations to PostgreSQL
python manage.py migrate
```

## Step 4: Create Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

## Step 5: Verify Connection in pgAdmin

1. In pgAdmin, expand:
   - Servers → PostgreSQL → Databases → document_tracking → Schemas → public → Tables

2. You should see tables like:
   - `users`
   - `documents`
   - `document_history`
   - `document_shares`
   - And other Django tables

## Step 6: Start the Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000/api/health/` to verify the API is running.

## Common PostgreSQL Connection Settings

### Default PostgreSQL Settings:
- **Host:** `localhost` or `127.0.0.1`
- **Port:** `5432`
- **User:** `postgres`
- **Password:** (the one you set during PostgreSQL installation)

### If PostgreSQL is on a different machine:
```env
DB_HOST=192.168.1.100  # IP address of PostgreSQL server
DB_PORT=5432
```

## Troubleshooting

### Error: "password authentication failed for user postgres"
- Check your PostgreSQL password in `.env`
- Verify you can login to pgAdmin with the same credentials

### Error: "could not connect to server"
- Make sure PostgreSQL service is running
- Check Windows Services: `services.msc` → Look for "postgresql-x64-XX"
- Start the service if it's stopped

### Error: "database does not exist"
- Create the database in pgAdmin first (Step 1)
- Make sure `DB_NAME` in `.env` matches the database name

### Error: "psycopg2 not installed"
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org psycopg2-binary
```

### Check PostgreSQL Service Status
```bash
# In PowerShell (as Administrator)
Get-Service -Name postgresql*
```

### Start PostgreSQL Service
```bash
# In PowerShell (as Administrator)
Start-Service postgresql-x64-XX  # Replace XX with your version
```

## Viewing Data in pgAdmin

### View Table Data:
1. Navigate to: Databases → document_tracking → Schemas → public → Tables
2. Right-click on a table (e.g., `users`)
3. Select "View/Edit Data" → "All Rows"

### Run SQL Queries:
1. Right-click on `document_tracking` database
2. Select "Query Tool"
3. Write your SQL query:
```sql
SELECT * FROM users;
SELECT * FROM documents;
```

## Backup Database

### Using pgAdmin:
1. Right-click on `document_tracking` database
2. Select "Backup..."
3. Choose file location and format
4. Click "Backup"

### Using Command Line:
```bash
pg_dump -U postgres -d document_tracking > backup.sql
```

## Restore Database

### Using pgAdmin:
1. Right-click on `document_tracking` database
2. Select "Restore..."
3. Choose backup file
4. Click "Restore"

### Using Command Line:
```bash
psql -U postgres -d document_tracking < backup.sql
```

## Switch Back to SQLite (Optional)

If you want to switch back to SQLite, simply remove or comment out the database settings in `.env`:

```env
# DB_ENGINE=postgresql
# DB_NAME=document_tracking
# DB_USER=postgres
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=5432
```

The system will automatically fall back to SQLite.

## Performance Tips

### Create Indexes (Optional):
```sql
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_owner ON documents(owner_id);
CREATE INDEX idx_documents_created ON documents(created_at);
```

### Connection Pooling:
For production, consider using connection pooling:
```bash
pip install django-db-connection-pool
```

## Next Steps

1. ✅ PostgreSQL connected
2. ✅ Database created
3. ✅ Migrations applied
4. 🚀 Start building your application!

## Useful pgAdmin Features

- **Query Tool**: Write and execute SQL queries
- **ERD Tool**: Visualize database relationships
- **Import/Export**: Import CSV data or export tables
- **Monitoring**: View active connections and queries
- **Backup/Restore**: Database backup and recovery

## Need Help?

- PostgreSQL Docs: https://www.postgresql.org/docs/
- Django Database Docs: https://docs.djangoproject.com/en/5.0/ref/databases/
- pgAdmin Docs: https://www.pgadmin.org/docs/
