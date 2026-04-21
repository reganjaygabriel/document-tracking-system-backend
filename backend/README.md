# Document Tracking System - Django Backend

A Django REST API for managing document uploads, tracking, and user authentication.

## Features

- 🔐 User authentication (register/login) with JWT tokens
- 📄 Document upload and management
- 📊 Document status tracking (Pending, Approved, Rejected, In Review)
- 📝 Document history and audit trail
- 🔍 Search and filter documents
- 📈 Document statistics and analytics
- 👥 User management with roles
- 🗄️ SQLite database (easily switchable to PostgreSQL/MySQL)
- 🎨 Django Admin interface

## Tech Stack

- **Django 5.0** - Web framework
- **Django REST Framework** - API framework
- **Simple JWT** - JWT authentication
- **PostgreSQL** - Primary database (SQLite fallback)
- **psycopg2** - PostgreSQL adapter

## Setup Instructions

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv
```

Activate virtual environment:
- **Windows**: `venv\Scripts\activate`
- **Mac/Linux**: `source venv/bin/activate`

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env`:

```bash
copy .env.example .env  # Windows
cp .env.example .env    # Mac/Linux
```

**For PostgreSQL (Recommended):**
Edit `.env` and update database settings:
```env
DB_NAME=document_tracking
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

See `POSTGRESQL_SETUP.md` for detailed PostgreSQL setup instructions.

**For SQLite (Quick Testing):**
Leave database settings empty or commented out in `.env`.

### 4. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 6. Run Development Server

```bash
python manage.py runserver
```

The server will run on `http://localhost:8000`

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register/` | Register new user | No |
| POST | `/api/auth/login/` | Login user | No |
| POST | `/api/auth/token/refresh/` | Refresh JWT token | No |
| GET | `/api/auth/me/` | Get current user profile | Yes |
| PUT | `/api/auth/profile/` | Update user profile | Yes |

### Documents

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/documents/` | List all documents | Yes |
| POST | `/api/documents/` | Upload new document | Yes |
| GET | `/api/documents/{id}/` | Get document details | Yes |
| PUT | `/api/documents/{id}/` | Update document | Yes |
| PATCH | `/api/documents/{id}/` | Partial update | Yes |
| DELETE | `/api/documents/{id}/` | Delete document | Yes |
| PATCH | `/api/documents/{id}/update_status/` | Update status | Yes |
| GET | `/api/documents/{id}/history/` | Get document history | Yes |
| GET | `/api/documents/statistics/` | Get statistics | Yes |

### Health Check

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/health/` | Check API status | No |

## API Usage Examples

### 1. Register User

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123",
    "full_name": "John Doe",
    "organization": "My Company"
  }'
```

Response:
```json
{
  "success": true,
  "message": "User registered successfully",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "full_name": "John Doe",
    "organization": "My Company",
    "role": "user"
  }
}
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 3. Upload Document

```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/document.pdf" \
  -F "name=My Document" \
  -F "description=Important document" \
  -F "category=Reports" \
  -F "status=Pending"
```

### 4. Get All Documents

```bash
curl -X GET "http://localhost:8000/api/documents/?status=Pending" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 5. Update Document Status

```bash
curl -X PATCH http://localhost:8000/api/documents/1/update_status/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Approved",
    "comment": "Looks good!"
  }'
```

### 6. Get Statistics

```bash
curl -X GET http://localhost:8000/api/documents/statistics/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Query Parameters

### List Documents

- `status` - Filter by status (Pending, In Review, Approved, Rejected)
- `category` - Filter by category
- `search` - Search in name, description, filename
- `page` - Page number (pagination)

Example:
```
GET /api/documents/?status=Pending&category=Reports&search=annual&page=1
```

## File Upload Specifications

- **Allowed file types**: 
  - PDF
  - Word (DOC, DOCX)
  - Excel (XLS, XLSX)
  - PowerPoint (PPT, PPTX)
  - Images (JPEG, PNG, GIF)
  - Text (TXT, CSV)
- **Maximum file size**: 10MB
- **Storage**: Files are stored in `media/documents/` directory

## Database Models

### User Model
- Custom user model extending Django's AbstractUser
- Fields: email, full_name, organization, role

### Document Model
- Stores document metadata and file reference
- Fields: name, file, status, owner, category, tags, etc.

### DocumentHistory Model
- Tracks all document changes
- Fields: document, action, changed_by, old_status, new_status, comment

### DocumentShare Model
- Manages document sharing between users
- Fields: document, shared_with, shared_by, permission

## Admin Interface

Access the Django admin at `http://localhost:8000/admin/`

Features:
- User management
- Document management
- View document history
- Manage document shares
- Search and filter capabilities

## Project Structure

```
backend/
├── document_tracking/
│   ├── __init__.py
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── api/
│   ├── __init__.py
│   ├── models.py        # Database models
│   ├── serializers.py   # DRF serializers
│   ├── views.py         # API views
│   ├── urls.py          # API URL routes
│   ├── admin.py         # Admin configuration
│   └── apps.py
├── media/               # Uploaded files
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables
└── README.md
```

## Security Features

- Password hashing with Django's built-in system
- JWT token authentication
- Role-based access control (user/admin)
- File type validation
- File size limits
- CORS configuration
- SQL injection prevention (Django ORM)

## Development Tips

### Run Tests
```bash
python manage.py test
```

### Create Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collect Static Files
```bash
python manage.py collectstatic
```

### Shell Access
```bash
python manage.py shell
```

### Database Shell
```bash
python manage.py dbshell
```

## Switching to PostgreSQL

1. Install psycopg2:
```bash
pip install psycopg2-binary
```

2. Update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'document_tracking',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Troubleshooting

### Migration Issues
```bash
python manage.py migrate --run-syncdb
```

### Clear Database
```bash
python manage.py flush
```

### Reset Migrations
```bash
# Delete migration files (except __init__.py)
# Then run:
python manage.py makemigrations
python manage.py migrate
```

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS`
3. Use PostgreSQL or MySQL
4. Set up proper SECRET_KEY
5. Configure static files serving
6. Use gunicorn or uwsgi
7. Set up nginx as reverse proxy
8. Enable HTTPS

## License

ISC
