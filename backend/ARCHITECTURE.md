# System Architecture

## Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Document Tracking System                 │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│              │         │              │         │              │
│   Frontend   │ ◄─────► │   Backend    │ ◄─────► │  PostgreSQL  │
│   (Vue.js)   │  HTTP   │   (Django)   │   SQL   │   Database   │
│              │         │              │         │              │
└──────────────┘         └──────────────┘         └──────────────┘
  Port: 3000               Port: 8000               Port: 5432
```

## Technology Stack

### Frontend
- **Framework:** Vue.js 3
- **Styling:** Tailwind CSS
- **Router:** Vue Router
- **HTTP Client:** Fetch API
- **Port:** 3000

### Backend
- **Framework:** Django 5.0
- **API:** Django REST Framework
- **Authentication:** JWT (Simple JWT)
- **CORS:** django-cors-headers
- **Port:** 8000

### Database
- **Primary:** PostgreSQL
- **Fallback:** SQLite
- **Admin Tool:** pgAdmin
- **Port:** 5432

## Database Schema

```
┌─────────────────┐
│     users       │
├─────────────────┤
│ id (PK)         │
│ username        │
│ email           │
│ full_name       │
│ organization    │
│ role            │
│ password_hash   │
│ created_at      │
│ updated_at      │
└─────────────────┘
        │
        │ owner_id
        ▼
┌─────────────────┐
│   documents     │
├─────────────────┤
│ id (PK)         │
│ document_id     │
│ name            │
│ file            │
│ file_type       │
│ file_size       │
│ status          │
│ owner_id (FK)   │
│ uploaded_by(FK) │
│ category        │
│ tags            │
│ is_deleted      │
│ created_at      │
│ updated_at      │
└─────────────────┘
        │
        ├──────────────────┐
        │                  │
        ▼                  ▼
┌─────────────────┐  ┌─────────────────┐
│document_history │  │ document_shares │
├─────────────────┤  ├─────────────────┤
│ id (PK)         │  │ id (PK)         │
│ document_id(FK) │  │ document_id(FK) │
│ action          │  │ shared_with(FK) │
│ changed_by (FK) │  │ shared_by (FK)  │
│ old_status      │  │ permission      │
│ new_status      │  │ created_at      │
│ comment         │  └─────────────────┘
│ created_at      │
└─────────────────┘
```

## API Flow

### Authentication Flow
```
┌────────┐                    ┌────────┐                    ┌──────────┐
│ Client │                    │ Django │                    │PostgreSQL│
└───┬────┘                    └───┬────┘                    └────┬─────┘
    │                             │                              │
    │ POST /api/auth/register     │                              │
    ├────────────────────────────►│                              │
    │                             │ INSERT INTO users            │
    │                             ├─────────────────────────────►│
    │                             │                              │
    │                             │◄─────────────────────────────┤
    │ JWT Token                   │                              │
    │◄────────────────────────────┤                              │
    │                             │                              │
    │ POST /api/auth/login        │                              │
    ├────────────────────────────►│                              │
    │                             │ SELECT FROM users            │
    │                             ├─────────────────────────────►│
    │                             │                              │
    │                             │◄─────────────────────────────┤
    │ JWT Token                   │                              │
    │◄────────────────────────────┤                              │
    │                             │                              │
```

### Document Upload Flow
```
┌────────┐                    ┌────────┐                    ┌──────────┐
│ Client │                    │ Django │                    │PostgreSQL│
└───┬────┘                    └───┬────┘                    └────┬─────┘
    │                             │                              │
    │ POST /api/documents/        │                              │
    │ (with file + JWT token)     │                              │
    ├────────────────────────────►│                              │
    │                             │ Validate JWT                 │
    │                             │ Validate file type/size      │
    │                             │ Save file to media/          │
    │                             │                              │
    │                             │ INSERT INTO documents        │
    │                             ├─────────────────────────────►│
    │                             │                              │
    │                             │ INSERT INTO document_history │
    │                             ├─────────────────────────────►│
    │                             │                              │
    │                             │◄─────────────────────────────┤
    │ Document metadata           │                              │
    │◄────────────────────────────┤                              │
    │                             │                              │
```

## File Structure

```
document-tracking-system/
│
├── frontend/                    # Vue.js Frontend
│   ├── src/
│   │   ├── views/
│   │   │   ├── Login.vue
│   │   │   ├── Signup.vue
│   │   │   └── Dashboard.vue
│   │   ├── router/
│   │   ├── App.vue
│   │   └── main.js
│   └── package.json
│
└── backend/                     # Django Backend
    ├── document_tracking/       # Project settings
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    │
    ├── api/                     # Main app
    │   ├── models.py           # Database models
    │   ├── serializers.py      # API serializers
    │   ├── views.py            # API endpoints
    │   ├── urls.py             # URL routing
    │   └── admin.py            # Admin interface
    │
    ├── media/                   # Uploaded files
    │   └── documents/
    │
    ├── manage.py
    ├── requirements.txt
    └── .env                     # Configuration
```

## Request/Response Flow

### Typical API Request
```
1. Client sends request with JWT token
   ↓
2. Django CORS middleware validates origin
   ↓
3. JWT authentication middleware validates token
   ↓
4. View function processes request
   ↓
5. Serializer validates/transforms data
   ↓
6. Model interacts with PostgreSQL
   ↓
7. Response serialized to JSON
   ↓
8. Response sent back to client
```

## Security Layers

```
┌─────────────────────────────────────────┐
│         Client Request                   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│    CORS Middleware                       │
│    ✓ Check allowed origins               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│    JWT Authentication                    │
│    ✓ Verify token signature              │
│    ✓ Check expiration                    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│    Permission Checks                     │
│    ✓ User role verification              │
│    ✓ Resource ownership                  │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│    Input Validation                      │
│    ✓ Serializer validation               │
│    ✓ File type/size checks               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│    Database Query (ORM)                  │
│    ✓ SQL injection prevention            │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         Response                         │
└─────────────────────────────────────────┘
```

## Deployment Architecture (Future)

```
┌──────────────────────────────────────────────────────┐
│                    Internet                           │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────┐
│                 Load Balancer                         │
└────────────────────┬─────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│   Web Server    │     │   Web Server    │
│   (Nginx)       │     │   (Nginx)       │
└────────┬────────┘     └────────┬────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│  App Server     │     │  App Server     │
│  (Gunicorn)     │     │  (Gunicorn)     │
│  Django         │     │  Django         │
└────────┬────────┘     └────────┬────────┘
         │                       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   PostgreSQL Server   │
         │   (Primary/Replica)   │
         └───────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   File Storage        │
         │   (S3 / Local)        │
         └───────────────────────┘
```

## Data Flow Summary

1. **User Registration/Login**
   - Client → Django API → PostgreSQL
   - JWT token generated and returned

2. **Document Upload**
   - Client → Django API
   - File saved to media/documents/
   - Metadata saved to PostgreSQL
   - History entry created

3. **Document Retrieval**
   - Client → Django API → PostgreSQL
   - Filtered by user permissions
   - Serialized and returned as JSON

4. **Status Update**
   - Client → Django API → PostgreSQL
   - Document status updated
   - History entry created
   - Response returned

## Performance Considerations

- **Database Indexing:** Applied on frequently queried fields
- **Query Optimization:** Django ORM with select_related/prefetch_related
- **File Storage:** Separate from database for better performance
- **Caching:** Can add Redis for session/query caching
- **Pagination:** Built-in DRF pagination (20 items per page)

## Scalability

Current setup supports:
- ✅ Multiple concurrent users
- ✅ Large file uploads (up to 10MB)
- ✅ Thousands of documents
- ✅ Full audit trail
- ✅ Role-based access control

Future enhancements:
- 🔄 Redis caching
- 🔄 Celery for async tasks
- 🔄 S3 for file storage
- 🔄 Docker containerization
- 🔄 Kubernetes orchestration
