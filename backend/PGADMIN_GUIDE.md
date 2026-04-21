# pgAdmin Complete Guide

## What is pgAdmin?

pgAdmin is a graphical interface for managing PostgreSQL databases. Think of it as a visual tool to:
- Create and manage databases
- View and edit table data
- Run SQL queries
- Monitor database performance
- Backup and restore data

---

## Opening pgAdmin

1. **Windows Start Menu** → Search "pgAdmin"
2. Or find it in: `C:\Program Files\PostgreSQL\XX\pgAdmin 4\bin\pgAdmin4.exe`

---

## First Time Setup in pgAdmin

### 1. Set Master Password (First Launch)
- pgAdmin will ask for a master password
- This is for pgAdmin itself, not PostgreSQL
- Choose a password and remember it

### 2. Connect to PostgreSQL Server
- In the left panel, expand **Servers**
- Click on **PostgreSQL XX** (your version)
- Enter your PostgreSQL password (the one you set during installation)
- Check "Save Password" for convenience

---

## Creating the Database

### Method 1: Using GUI (Recommended for Beginners)

1. **Expand Servers** → **PostgreSQL** → **Databases**
2. **Right-click on "Databases"**
3. Select **Create** → **Database...**
4. In the dialog:
   - **Database:** `document_tracking`
   - **Owner:** `postgres`
   - **Encoding:** `UTF8`
5. Click **Save**

### Method 2: Using SQL Query

1. Right-click on **PostgreSQL** server
2. Select **Query Tool**
3. Paste this SQL:
```sql
CREATE DATABASE document_tracking
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8';
```
4. Click the **Execute** button (▶️) or press F5

---

## Viewing Your Django Tables

After running `python manage.py migrate`:

1. **Navigate to:**
   ```
   Servers → PostgreSQL → Databases → document_tracking → Schemas → public → Tables
   ```

2. **You should see tables like:**
   - `api_user` (or `users`)
   - `api_document` (or `documents`)
   - `api_documenthistory`
   - `api_documentshare`
   - `django_migrations`
   - `auth_*` tables
   - etc.

---

## Viewing Table Data

### Method 1: View All Rows
1. Right-click on a table (e.g., `api_document`)
2. Select **View/Edit Data** → **All Rows**
3. Data appears in a spreadsheet-like view

### Method 2: Using SQL Query
1. Right-click on `document_tracking` database
2. Select **Query Tool**
3. Write SQL:
```sql
SELECT * FROM api_document;
SELECT * FROM api_user;
```
4. Click Execute (▶️)

---

## Common pgAdmin Tasks

### 1. Add Data Manually
1. View table data (see above)
2. Click **Add Row** button (➕)
3. Fill in the fields
4. Click **Save**

### 2. Edit Data
1. View table data
2. Click on a cell to edit
3. Make changes
4. Click **Save**

### 3. Delete Data
1. View table data
2. Select row(s)
3. Click **Delete** button (🗑️)
4. Confirm deletion

### 4. Run Custom Queries
```sql
-- Get all pending documents
SELECT * FROM api_document WHERE status = 'Pending';

-- Count documents by status
SELECT status, COUNT(*) 
FROM api_document 
GROUP BY status;

-- Get recent documents
SELECT name, created_at 
FROM api_document 
ORDER BY created_at DESC 
LIMIT 10;
```

### 5. Export Data
1. Right-click on table
2. Select **Import/Export...**
3. Choose **Export**
4. Select format (CSV, JSON, etc.)
5. Choose file location
6. Click **OK**

### 6. Backup Database
1. Right-click on `document_tracking` database
2. Select **Backup...**
3. Choose filename and location
4. Format: **Custom** or **Plain**
5. Click **Backup**

### 7. Restore Database
1. Right-click on `document_tracking` database
2. Select **Restore...**
3. Choose backup file
4. Click **Restore**

---

## Understanding the Interface

### Left Panel (Browser)
- **Servers:** Your PostgreSQL connections
- **Databases:** List of databases
- **Schemas:** Database structure (usually "public")
- **Tables:** Your data tables
- **Views:** Saved queries
- **Functions:** Stored procedures

### Top Toolbar
- **🔌 Connect:** Connect to server
- **❌ Disconnect:** Disconnect from server
- **🔄 Refresh:** Reload data
- **🔍 Query Tool:** Open SQL editor
- **📊 Dashboard:** View statistics

### Query Tool Buttons
- **▶️ Execute:** Run SQL query (F5)
- **💾 Save:** Save query to file
- **📂 Open:** Load query from file
- **🗑️ Clear:** Clear query editor

---

## Useful SQL Queries for Django

### Check Django Migrations
```sql
SELECT * FROM django_migrations ORDER BY applied DESC;
```

### View All Users
```sql
SELECT id, username, email, full_name, role, created_at 
FROM api_user;
```

### View All Documents
```sql
SELECT id, name, status, owner_id, created_at 
FROM api_document 
WHERE is_deleted = false;
```

### Document Statistics
```sql
SELECT 
    status, 
    COUNT(*) as count,
    SUM(file_size) as total_size
FROM api_document 
WHERE is_deleted = false
GROUP BY status;
```

### Recent Activity
```sql
SELECT 
    d.name,
    dh.action,
    u.full_name as changed_by,
    dh.created_at
FROM api_documenthistory dh
JOIN api_document d ON dh.document_id = d.id
JOIN api_user u ON dh.changed_by_id = u.id
ORDER BY dh.created_at DESC
LIMIT 20;
```

---

## pgAdmin Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| F5 | Execute query |
| Ctrl + Space | Auto-complete |
| Ctrl + Shift + C | Comment line |
| Ctrl + / | Toggle comment |
| Ctrl + S | Save query |
| Ctrl + O | Open query |
| F7 | Format SQL |

---

## Monitoring Database

### 1. Dashboard
- Right-click on `document_tracking`
- Select **Dashboard**
- View:
  - Server activity
  - Database size
  - Active connections
  - Transaction rate

### 2. Server Activity
- Right-click on PostgreSQL server
- Select **Dashboard**
- View:
  - Active sessions
  - Database statistics
  - Server status

---

## Security Best Practices

### 1. Create Application User (Recommended)
Instead of using `postgres` user:

```sql
-- Create new user
CREATE USER doctrack_user WITH PASSWORD 'secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE document_tracking TO doctrack_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO doctrack_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO doctrack_user;
```

Then update `.env`:
```env
DB_USER=doctrack_user
DB_PASSWORD=secure_password
```

### 2. Regular Backups
- Schedule weekly backups
- Store backups in safe location
- Test restore process

### 3. Monitor Connections
- Check active connections regularly
- Close idle connections
- Set connection limits

---

## Troubleshooting in pgAdmin

### Can't Connect to Server
1. Check PostgreSQL service is running:
   - Windows Services → `postgresql-x64-XX`
2. Verify port 5432 is not blocked
3. Check firewall settings

### "Permission Denied" Errors
1. Make sure you're logged in as `postgres` or database owner
2. Check user privileges:
```sql
SELECT * FROM information_schema.role_table_grants 
WHERE grantee = 'your_username';
```

### Slow Queries
1. Use **Explain** button in Query Tool
2. Check for missing indexes
3. Analyze query execution plan

### Database Size Issues
Check database size:
```sql
SELECT 
    pg_database.datname,
    pg_size_pretty(pg_database_size(pg_database.datname)) AS size
FROM pg_database
WHERE datname = 'document_tracking';
```

---

## Advanced Features

### 1. ERD (Entity Relationship Diagram)
1. Right-click on `document_tracking`
2. Select **ERD For Database**
3. View visual representation of tables and relationships

### 2. Query History
- View → **Query History**
- See all previously executed queries

### 3. Explain Plan
- Write a query
- Click **Explain** button
- View query execution plan

### 4. Maintenance
- Right-click on table
- Select **Maintenance**
- Options:
  - **VACUUM:** Clean up dead rows
  - **ANALYZE:** Update statistics
  - **REINDEX:** Rebuild indexes

---

## Tips & Tricks

1. **Save Frequently Used Queries**
   - Save as `.sql` files
   - Create a queries folder

2. **Use Filters**
   - When viewing data, use filter icon
   - Quick way to find specific records

3. **Keyboard Navigation**
   - Use Tab to move between fields
   - Use arrow keys in data grid

4. **Copy Data**
   - Select cells in data view
   - Ctrl+C to copy
   - Paste into Excel or other tools

5. **Multiple Query Windows**
   - Open multiple Query Tools
   - Work on different queries simultaneously

---

## Resources

- **pgAdmin Documentation:** https://www.pgadmin.org/docs/
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/
- **SQL Tutorial:** https://www.postgresql.org/docs/current/tutorial.html

---

## Quick Reference Card

### Essential Commands
```sql
-- List all tables
\dt

-- Describe table structure
\d table_name

-- List all databases
\l

-- Connect to database
\c database_name

-- Show current database
SELECT current_database();

-- Show current user
SELECT current_user;
```

### Common Operations
- **Create Database:** Right-click Databases → Create
- **View Data:** Right-click Table → View/Edit Data
- **Run Query:** Right-click Database → Query Tool
- **Backup:** Right-click Database → Backup
- **Refresh:** F5 or Refresh button

---

## Need More Help?

- Check `POSTGRESQL_SETUP.md` for Django-specific setup
- See `DATABASE_SETUP_SUMMARY.md` for overview
- Run `test_db_connection.py` to verify connection
