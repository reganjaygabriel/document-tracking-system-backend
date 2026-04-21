# Quick PostgreSQL Setup - 5 Minutes

## Step 1: Create Database in pgAdmin (2 min)

1. Open **pgAdmin**
2. Right-click **Databases** → **Create** → **Database**
3. Name: `document_tracking`
4. Click **Save**

## Step 2: Update .env File (1 min)

Edit `backend/.env`:

```env
DB_NAME=document_tracking
DB_USER=postgres
DB_PASSWORD=YOUR_POSTGRES_PASSWORD
DB_HOST=localhost
DB_PORT=5432
```

**⚠️ Replace `YOUR_POSTGRES_PASSWORD` with your actual password!**

## Step 3: Run Migrations (2 min)

```bash
cd backend
venv\Scripts\activate
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## Step 4: Test Connection

```bash
python test_db_connection.py
```

## Step 5: Start Server

```bash
python manage.py runserver
```

## ✅ Done!

Visit: http://localhost:8000/api/health/

---

## Troubleshooting

### Can't connect?
1. Check PostgreSQL is running: `services.msc` → Find "postgresql"
2. Verify password in `.env` matches pgAdmin password
3. Make sure database `document_tracking` exists

### Need help?
See `POSTGRESQL_SETUP.md` for detailed instructions.
