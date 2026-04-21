# Database Setup Summary

## 🎯 You Have 2 Options

### Option 1: PostgreSQL (Recommended for Production)
✅ Better performance  
✅ Production-ready  
✅ Better for multiple users  
✅ View data in pgAdmin  

**Setup Time:** 5 minutes  
**Guide:** See `QUICK_POSTGRESQL_SETUP.md`

### Option 2: SQLite (Quick Testing)
✅ No setup required  
✅ Good for development  
✅ Single file database  
⚠️ Not recommended for production  

**Setup Time:** 0 minutes (already configured)

---

## 📊 Current Configuration

Your Django backend is configured to use **PostgreSQL** by default, with automatic fallback to SQLite if PostgreSQL is not configured.

### Check Your `.env` File:

```env
# If these are set → Uses PostgreSQL
DB_NAME=document_tracking
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# If password is empty → Falls back to SQLite
```

---

## 🚀 Quick Start with PostgreSQL

### 1. Create Database in pgAdmin
```
Open pgAdmin → Right-click Databases → Create → Database
Name: document_tracking
```

### 2. Update Password in `.env`
```env
DB_PASSWORD=your_actual_postgres_password
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Test Connection
```bash
python test_db_connection.py
```

---

## 🔍 How to Check Which Database You're Using

Run this command:
```bash
python test_db_connection.py
```

It will show:
- ✅ PostgreSQL: `Engine: django.db.backends.postgresql`
- ✅ SQLite: `Engine: django.db.backends.sqlite3`

---

## 📁 Files Created for You

| File | Purpose |
|------|---------|
| `POSTGRESQL_SETUP.md` | Detailed PostgreSQL setup guide |
| `QUICK_POSTGRESQL_SETUP.md` | 5-minute quick start |
| `create_database.sql` | SQL script to create database |
| `test_db_connection.py` | Test your database connection |
| `.env` | Database configuration |

---

## 🎓 What You Need to Know

### PostgreSQL Connection Info:
- **Host:** localhost
- **Port:** 5432
- **Database:** document_tracking
- **User:** postgres
- **Password:** (your PostgreSQL password)

### Where to Find Your PostgreSQL Password:
- It's the password you set when installing PostgreSQL
- Same password you use to login to pgAdmin

### Common PostgreSQL Ports:
- Default: `5432`
- Alternative: `5433` (if 5432 is in use)

---

## ✅ Verification Checklist

Before running migrations, verify:

- [ ] PostgreSQL is installed
- [ ] pgAdmin is working
- [ ] Database `document_tracking` exists in pgAdmin
- [ ] `.env` file has correct password
- [ ] PostgreSQL service is running

Check service:
```bash
# PowerShell (as Administrator)
Get-Service -Name postgresql*
```

---

## 🆘 Need Help?

### Quick Fixes:

**"Connection refused"**
→ Start PostgreSQL service in Windows Services

**"Password authentication failed"**
→ Check password in `.env` matches pgAdmin password

**"Database does not exist"**
→ Create database in pgAdmin first

**"psycopg2 not found"**
→ Run: `pip install psycopg2-binary`

### Detailed Help:
- See `POSTGRESQL_SETUP.md` for troubleshooting
- See `README.md` for full documentation

---

## 🎯 Recommended Next Steps

1. ✅ Set up PostgreSQL (5 minutes)
2. ✅ Run migrations
3. ✅ Create superuser
4. ✅ Start server
5. 🚀 Start building!

**Ready to start?** → Open `QUICK_POSTGRESQL_SETUP.md`
