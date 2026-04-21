# Quick Start Guide

## Windows Setup (Easiest)

1. **Run the setup script:**
   ```bash
   cd backend
   setup.bat
   ```

2. **Create admin user:**
   ```bash
   venv\Scripts\activate
   python manage.py createsuperuser
   ```

3. **Start the server:**
   ```bash
   python manage.py runserver
   ```

4. **Access the API:**
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/
   - Health Check: http://localhost:8000/api/health/

## Manual Setup

### Step 1: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 5: Run Server
```bash
python manage.py runserver
```

## Test the API

### 1. Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"test123456\",\"full_name\":\"Test User\"}"
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"test123456\"}"
```

Copy the `token` from the response.

### 3. Get Documents
```bash
curl -X GET http://localhost:8000/api/documents/ ^
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Common Commands

### Activate Virtual Environment
```bash
venv\Scripts\activate
```

### Deactivate Virtual Environment
```bash
deactivate
```

### Run Server
```bash
python manage.py runserver
```

### Run on Different Port
```bash
python manage.py runserver 8080
```

### Create Migrations
```bash
python manage.py makemigrations
```

### Apply Migrations
```bash
python manage.py migrate
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Access Django Shell
```bash
python manage.py shell
```

## Default Ports

- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:3000 (Vue.js)

## Troubleshooting

### "python not found"
Make sure Python is installed and added to PATH.

### "pip not found"
```bash
python -m pip install --upgrade pip
```

### Port already in use
```bash
python manage.py runserver 8080
```

### Database locked
Close any database browser tools and restart the server.

### Migration errors
```bash
python manage.py migrate --run-syncdb
```

## Next Steps

1. ✅ Backend is running
2. 📱 Start the frontend: `cd frontend && npm run dev`
3. 🔗 Connect frontend to backend (update API URLs)
4. 🎨 Customize and build features!

## Need Help?

- Check `README.md` for detailed documentation
- Visit Django docs: https://docs.djangoproject.com/
- Visit DRF docs: https://www.django-rest-framework.org/
