# Document Table Structure

## Overview

The `documents` table stores all uploaded documents with complete metadata and tracking information.

## Table: documents

```
┌─────────────────────┬──────────────┬─────────────┬──────────────────────────┐
│ Column Name         │ Data Type    │ Nullable    │ Description              │
├─────────────────────┼──────────────┼─────────────┼──────────────────────────┤
│ id                  │ INTEGER      │ NOT NULL    │ Primary Key              │
│ document_id         │ UUID         │ NOT NULL    │ Unique identifier        │
│ name                │ VARCHAR(255) │ NOT NULL    │ Document display name    │
│ original_filename   │ VARCHAR(255) │ NOT NULL    │ Original file name       │
│ file                │ VARCHAR(500) │ NOT NULL    │ File path                │
│ file_type           │ VARCHAR(100) │ NOT NULL    │ PDF, DOCX, XLSX, etc.    │
│ file_size           │ BIGINT       │ NOT NULL    │ Size in bytes            │
│ mime_type           │ VARCHAR(100) │ NULL        │ MIME type                │
│ description         │ TEXT         │ NULL        │ Document description     │
│ status              │ VARCHAR(50)  │ NOT NULL    │ Pending/Approved/etc.    │
│ owner_id            │ INTEGER      │ NOT NULL    │ FK → users.id            │
│ uploaded_by_id      │ INTEGER      │ NOT NULL    │ FK → users.id            │
│ category            │ VARCHAR(100) │ NULL        │ Document category        │
│ tags                │ JSON         │ NULL        │ Tags array               │
│ version             │ INTEGER      │ NOT NULL    │ Version number           │
│ is_deleted          │ BOOLEAN      │ NOT NULL    │ Soft delete flag         │
│ created_at          │ TIMESTAMP    │ NOT NULL    │ Creation time            │
│ updated_at          │ TIMESTAMP    │ NOT NULL    │ Last update time         │
└─────────────────────┴──────────────┴─────────────┴──────────────────────────┘
```

## Status Values

The `status` field can have these values:
- **Pending** - Newly uploaded, awaiting review
- **In Review** - Currently being reviewed
- **Approved** - Approved and accepted
- **Rejected** - Rejected with reason

## Relationships

```
┌─────────────┐
│    users    │
│             │
│ id (PK)     │
│ username    │
│ email       │
│ full_name   │
└──────┬──────┘
       │
       │ owner_id
       │ uploaded_by_id
       │
       ▼
┌─────────────────┐
│   documents     │
│                 │
│ id (PK)         │
│ document_id     │
│ name            │
│ file            │
│ status          │
│ owner_id (FK)   │
│ uploaded_by(FK) │
└────────┬────────┘
         │
         ├─────────────────┐
         │                 │
         ▼                 ▼
┌──────────────────┐  ┌──────────────────┐
│document_history  │  │ document_shares  │
│                  │  │                  │
│ id (PK)          │  │ id (PK)          │
│ document_id (FK) │  │ document_id (FK) │
│ action           │  │ shared_with (FK) │
│ changed_by (FK)  │  │ shared_by (FK)   │
│ old_status       │  │ permission       │
│ new_status       │  │ created_at       │
│ comment          │  └──────────────────┘
│ created_at       │
└──────────────────┘
```

## Example Data

### Sample Document Record

```json
{
  "id": 1,
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Annual Report 2026",
  "original_filename": "annual_report_2026.pdf",
  "file": "documents/550e8400-e29b-41d4-a716-446655440000.pdf",
  "file_type": "PDF",
  "file_size": 2458624,
  "mime_type": "application/pdf",
  "description": "Company annual financial report for 2026",
  "status": "Approved",
  "owner_id": 1,
  "uploaded_by_id": 1,
  "category": "Financial Reports",
  "tags": ["annual", "financial", "2026"],
  "version": 1,
  "is_deleted": false,
  "created_at": "2026-04-21T10:30:00Z",
  "updated_at": "2026-04-21T14:45:00Z"
}
```

## Indexes

For better query performance, these indexes are automatically created:

```sql
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_owner ON documents(owner_id);
CREATE INDEX idx_documents_created ON documents(created_at);
CREATE INDEX idx_documents_deleted ON documents(is_deleted);
```

## Common Queries

### Get all documents for a user
```sql
SELECT * FROM documents 
WHERE owner_id = 1 
  AND is_deleted = false 
ORDER BY created_at DESC;
```

### Get pending documents
```sql
SELECT * FROM documents 
WHERE status = 'Pending' 
  AND is_deleted = false;
```

### Get documents by category
```sql
SELECT * FROM documents 
WHERE category = 'Financial Reports' 
  AND is_deleted = false;
```

### Search documents
```sql
SELECT * FROM documents 
WHERE (name ILIKE '%report%' OR description ILIKE '%report%')
  AND is_deleted = false;
```

### Get document with owner info
```sql
SELECT 
    d.*,
    u.full_name as owner_name,
    u.email as owner_email
FROM documents d
JOIN users u ON d.owner_id = u.id
WHERE d.id = 1;
```

### Count documents by status
```sql
SELECT 
    status,
    COUNT(*) as count,
    SUM(file_size) as total_size
FROM documents
WHERE is_deleted = false
GROUP BY status;
```

## File Storage

Files are stored in the `media/documents/` directory:

```
backend/
└── media/
    └── documents/
        ├── 550e8400-e29b-41d4-a716-446655440000.pdf
        ├── 660e8400-e29b-41d4-a716-446655440001.docx
        └── 770e8400-e29b-41d4-a716-446655440002.xlsx
```

## Constraints

- `document_id` must be unique
- `owner_id` must reference a valid user
- `uploaded_by_id` must reference a valid user
- `status` must be one of: Pending, In Review, Approved, Rejected
- `file_size` must be positive
- `version` must be positive

## Triggers (Automatic)

Django automatically handles:
- Setting `created_at` on insert
- Updating `updated_at` on every update
- Generating UUID for `document_id`

## Soft Delete

Documents are never physically deleted. Instead:
- `is_deleted` is set to `true`
- Document remains in database for audit purposes
- Queries filter out deleted documents by default

## API Response Example

When you fetch a document via API:

```json
{
  "success": true,
  "document": {
    "id": 1,
    "document_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Annual Report 2026",
    "original_filename": "annual_report_2026.pdf",
    "file": "/media/documents/550e8400-e29b-41d4-a716-446655440000.pdf",
    "file_url": "http://localhost:8000/media/documents/550e8400-e29b-41d4-a716-446655440000.pdf",
    "file_type": "PDF",
    "file_size": 2458624,
    "mime_type": "application/pdf",
    "description": "Company annual financial report for 2026",
    "status": "Approved",
    "owner": 1,
    "owner_name": "John Doe",
    "owner_email": "john@example.com",
    "uploaded_by": 1,
    "uploaded_by_name": "John Doe",
    "category": "Financial Reports",
    "tags": ["annual", "financial", "2026"],
    "version": 1,
    "created_at": "2026-04-21T10:30:00Z",
    "updated_at": "2026-04-21T14:45:00Z"
  }
}
```

## Security

- Files are validated for type and size before upload
- Only authenticated users can upload documents
- Users can only access their own documents (unless admin)
- File paths are randomized to prevent guessing
- Soft delete preserves audit trail

## Backup Recommendations

Regular backups should include:
1. PostgreSQL database (all tables)
2. `media/documents/` directory (all files)

Backup command:
```bash
# Database
pg_dump -U postgres document-tracking-db > backup.sql

# Files
tar -czf media_backup.tar.gz media/
```
