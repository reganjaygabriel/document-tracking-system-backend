#!/usr/bin/env python
"""
Quick script to check document status in database
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'document_tracking.settings')
django.setup()

from api.models import Document, User

print("=" * 60)
print("DOCUMENT DATABASE CHECK")
print("=" * 60)

# Total documents
total = Document.objects.count()
print(f"\n📊 Total Documents in Database: {total}")

# Active documents (not deleted, not archived)
active = Document.objects.filter(is_deleted=False, is_archived=False).count()
print(f"✅ Active Documents: {active}")

# Deleted documents
deleted = Document.objects.filter(is_deleted=True).count()
print(f"🗑️  Deleted Documents: {deleted}")

# Archived documents
archived = Document.objects.filter(is_archived=True).count()
print(f"🗄️  Archived Documents: {archived}")

# By status
print("\n📋 Documents by Status:")
for status in ['Pending', 'In Review', 'Approved', 'Rejected']:
    count = Document.objects.filter(status=status, is_deleted=False, is_archived=False).count()
    print(f"   {status}: {count}")

# By user
print("\n👥 Documents by User:")
users = User.objects.all()
for user in users:
    user_docs = Document.objects.filter(owner=user, is_deleted=False, is_archived=False).count()
    if user_docs > 0:
        print(f"   {user.full_name} ({user.email}): {user_docs} documents")

# Recent documents
print("\n📄 Recent Documents (last 5):")
recent = Document.objects.filter(is_deleted=False, is_archived=False).order_by('-created_at')[:5]
for doc in recent:
    print(f"   - {doc.name} ({doc.status}) - Owner: {doc.owner.full_name}")

print("\n" + "=" * 60)
print("✅ Database check complete!")
print("=" * 60)
