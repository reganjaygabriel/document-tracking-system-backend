# 📄 Document Tracking System

A full-stack document management system built with Django REST Framework and Vue.js. Upload, manage, preview, and track documents with real-time statistics and a modern, responsive interface.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Django](https://img.shields.io/badge/django-4.0+-green.svg)
![Vue](https://img.shields.io/badge/vue-3.0+-brightgreen.svg)

## ✨ Features

### 🔐 Authentication
- User registration and login
- JWT token-based authentication
- Secure session management
- Role-based access control

### 📤 Document Management
- **Upload**: Drag & drop or browse to upload documents
- **View**: Preview PDFs, images, and text files directly in browser
- **Edit**: Update document details (name, description, category, status)
- **Delete**: Soft delete with confirmation
- **Download**: Download original files
- **Search**: Find documents by name
- **Filter**: Filter by status and category

### 📊 Dashboard
- Real-time statistics (total, pending, approved, rejected)
- Status distribution graph with live updates
- Recent documents table
- Quick actions menu

### 🎨 User Interface
- Modern, responsive design
- Grid and list view options
- Smooth animations and transitions
- Loading states and feedback messages
- Mobile-friendly layout

### 📁 Supported File Types
- **Documents**: PDF, Word (DOC, DOCX)
- **Spreadsheets**: Excel (XLS, XLSX)
- **Presentations**: PowerPoint (PPT, PPTX)
- **Images**: JPG, JPEG, PNG, GIF
- **Text**: TXT, CSV

## 🛠️ Tech Stack

### Backend
- **Framework**: Django 4.x + Django REST Framework
- **Database**: PostgreSQL (with SQLite fallback)
- **Authentication**: JWT (djangorestframework-simplejwt)
- **File Storage**: Django file storage system
- **API**: RESTful API design

### Frontend
- **Framework**: Vue.js 3
- **Styling**: Tailwind CSS
- **HTTP Client**: Fetch API
- **Routing**: Vue Router
- **State Management**: Vue Composition API

## 📋 Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- PostgreSQL 12 or higher (optional, SQLite works too)
- Git

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/document-tracking-system.git
cd document-tracking-system
```

### 2. Backend Setup

```bash
# Navigate to backend folder
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

Backend will run on: `http://localhost:8000`

### 3. Frontend Setup

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run on: `http://localhost:3000`

## 🔧 Configuration

### Backend (.env)

```env
# Database Configuration
DB_ENGINE=postgresql
DB_NAME=document_tracking
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Frontend

API endpoint is configured in Vue components:
```javascript
const API_URL = 'http://localhost:8000/api';
```

## 📖 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/login/` | Login user |
| GET | `/api/auth/profile/` | Get user profile |

### Document Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/documents/` | List all documents |
| POST | `/api/documents/` | Upload document |
| GET | `/api/documents/{id}/` | Get document details |
| PATCH | `/api/documents/{id}/` | Update document |
| DELETE | `/api/documents/{id}/` | Delete document |
| GET | `/api/documents/{id}/download/` | Download file |
| GET | `/api/documents/statistics/` | Get statistics |

## 🎯 Usage

### 1. Register/Login
- Navigate to `http://localhost:3000`
- Create an account or login
- You'll be redirected to the dashboard

### 2. Upload Documents
- Click "Upload Document" button
- Select or drag & drop a file
- Fill in document details
- Click "Upload"

### 3. Manage Documents
- **View**: Click "View" to preview the document
- **Edit**: Click "Edit" to update details
- **Delete**: Click "Delete" to remove document
- **Download**: Click "Download" in view modal

### 4. Search & Filter
- Use search bar to find documents
- Filter by status (Pending, Approved, etc.)
- Filter by category
- Switch between grid and list views

## 📸 Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Documents Page
![Documents](docs/screenshots/documents.png)

### File Preview
![Preview](docs/screenshots/preview.png)

## 🧪 Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm run test
```

## 📦 Project Structure

```
document-tracking-system/
├── backend/
│   ├── api/                    # API app
│   │   ├── models.py          # Database models
│   │   ├── views.py           # API views
│   │   ├── serializers.py     # DRF serializers
│   │   └── urls.py            # API routes
│   ├── document_tracking/     # Project settings
│   ├── media/                 # Uploaded files
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/             # Vue pages
│   │   ├── router/            # Vue router
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/
│   └── package.json
├── docs/                      # Documentation
├── README.md
└── .gitignore
```

## 🔒 Security

- JWT token-based authentication
- Password hashing with Django's built-in system
- CORS protection
- Input validation and sanitization
- File type and size validation
- SQL injection prevention
- XSS protection

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Your Name**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- Email: your.email@example.com

## 🙏 Acknowledgments

- Django REST Framework documentation
- Vue.js documentation
- Tailwind CSS
- All contributors and supporters

## 📞 Support

For support, email your.email@example.com or open an issue on GitHub.

## 🗺️ Roadmap

- [ ] Bulk operations (edit/delete multiple documents)
- [ ] Document versioning
- [ ] Document sharing between users
- [ ] Comments and annotations
- [ ] Advanced search with filters
- [ ] Email notifications
- [ ] Mobile app
- [ ] Cloud storage integration (AWS S3, Google Drive)
- [ ] OCR for scanned documents
- [ ] AI-powered document classification

## 📊 Status

Project is: **Active Development** 🚀

## 🎉 Features Completed

- ✅ User authentication
- ✅ Document upload
- ✅ Document CRUD operations
- ✅ File preview (PDF, images, text)
- ✅ Real-time statistics
- ✅ Search and filter
- ✅ Responsive UI
- ✅ Edit and delete functionality

---

**Made with ❤️ using Django and Vue.js**
