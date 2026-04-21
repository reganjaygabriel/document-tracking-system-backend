# 🚀 START HERE - Django Backend Setup

Welcome! This guide will get your Django backend connected to PostgreSQL in **5 minutes**.

---

## 📋 What You Have

✅ Django backend (already created)  
✅ PostgreSQL support (psycopg2 installed)  
✅ Configuration files ready  
✅ Comprehensive documentation  

---

## 🎯 Choose Your Path

### Path A: PostgreSQL (Recommended) - 5 minutes
**Best for:** Production, multiple users, viewing data in pgAdmin

👉 **Follow:** `QUICK_POSTGRESQL_SETUP.md`

### Path B: SQLite (Quick Test) - 0 minutes
**Best for:** Quick testing, single user, no setup

👉 **Already configured!** Just run migrations.

---

## 🚀 Quick Start (PostgreSQL)

### 1️⃣ Create Database (2 min)
Open **pgAdmin** → Right-click **Databases** → **Create** → **Database**  
Name: `document_tracking`

### 2️⃣ Configure Password (1 min)
Edit `backend/.env`:
```env
DB_PASSWORD=your_postgres_password_here
```

### 3️⃣ Run Migrations (2 min)
```bash
cd backend
venv\Scripts\activate
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4️⃣ Test & Start
```bash
python test_db_connection.py
python manage.py runserver
```

✅ **Done!** Visit: http://localhost:8000/api/health/

---

## 📚 Documentation Guide

| File | When to Use |
|------|-------------|
| **START_HERE.md** | 👈 You are here! |
| **QUICK_POSTGRESQL_SETUP.md** | Quick 5-minute setup |
| **POSTGRESQL_SETUP.md** | Detailed PostgreSQL guide |
| **PGADMIN_GUIDE.md** | How to use pgAdmin |
| **DATABASE_SETUP_SUMMARY.md** | Overview of options |
| **README.md** | Full API documentation |
| **QUICKSTART.md** | General quick start |

---

## 🆘 Common Issues

### "Can't connect to PostgreSQL"
1. Check PostgreSQL service is running
2. Verify password in `.env`
3. Make sure database exists in pgAdmin

### "psycopg2 not found"
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org psycopg2-binary
```

### "Database does not exist"
Create it in pgAdmin first (see step 1 above)

---

## ✅ Verification Checklist

Before starting, make sure:
- [ ] PostgreSQL is installed
- [ ] pgAdmin is working
- [ ] You know your PostgreSQL password
- [ ] Virtual environment is activated

---

## 🎓 What's Next?

After setup:
1. ✅ Create superuser: `python manage.py createsuperuser`
2. ✅ Access admin: http://localhost:8000/admin/
3. ✅ Test API: http://localhost:8000/api/health/
4. ✅ View data in pgAdmin
5. 🚀 Connect your frontend!

---

## 🔗 Quick Links

- **API Endpoints:** See `README.md` → API Endpoints section
- **Test Connection:** Run `test_connection.bat`
- **View Database:** Open pgAdmin → document_tracking
- **Admin Panel:** http://localhost:8000/admin/

---

## 💡 Pro Tips

1. **Save your password** - Write down your PostgreSQL password
2. **Use pgAdmin** - Great for viewing and managing data
3. **Regular backups** - Backup your database regularly
4. **Read the docs** - Check `POSTGRESQL_SETUP.md` for details

---

## 🎯 Recommended Reading Order

1. **START_HERE.md** ← You are here
2. **QUICK_POSTGRESQL_SETUP.md** ← Do this next
3. **PGADMIN_GUIDE.md** ← Learn pgAdmin
4. **README.md** ← Full documentation

---

## 📞 Need Help?

- **Connection issues:** See `POSTGRESQL_SETUP.md` → Troubleshooting
- **pgAdmin help:** See `PGADMIN_GUIDE.md`
- **API help:** See `README.md`

---

## ⚡ Super Quick Start (If you know what you're doing)

```bash
# 1. Create database in pgAdmin: document_tracking
# 2. Update .env with your password
# 3. Run:
cd backend
venv\Scripts\activate
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

**Ready?** → Open `QUICK_POSTGRESQL_SETUP.md` and let's go! 🚀
