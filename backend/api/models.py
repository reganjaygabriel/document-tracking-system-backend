from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import timedelta
import uuid
import os


def profile_picture_upload_path(instance, filename):
    """Generate upload path for profile pictures"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('profile_pictures', filename)


class User(AbstractUser):
    """Custom User model with optimized indexes and security features"""
    full_name = models.CharField(max_length=255)
    organization = models.CharField(max_length=255, blank=True, null=True)
    role = models.CharField(
        max_length=50,
        choices=[('user', 'User'), ('admin', 'Admin')],
        default='user'
    )
    profile_picture = models.ImageField(upload_to=profile_picture_upload_path, blank=True, null=True)
    
    # Security fields for account lockout
    failed_login_attempts = models.IntegerField(default=0)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email
    
    def is_account_locked(self):
        """Check if account is currently locked"""
        if self.account_locked_until:
            if timezone.now() < self.account_locked_until:
                return True
            else:
                # Unlock account
                self.account_locked_until = None
                self.failed_login_attempts = 0
                self.save()
        return False
    
    def increment_failed_login(self):
        """Increment failed login attempts and lock if needed"""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            # Lock for 30 minutes
            self.account_locked_until = timezone.now() + timedelta(minutes=30)
        self.save()
    
    def reset_failed_login(self):
        """Reset failed login attempts"""
        self.failed_login_attempts = 0
        self.account_locked_until = None
        self.save()

    class Meta:
        db_table = 'users'
        indexes = [
            models.Index(fields=['email'], name='idx_user_email'),
            models.Index(fields=['role'], name='idx_user_role'),
            models.Index(fields=['is_active'], name='idx_user_active'),
            models.Index(fields=['created_at'], name='idx_user_created'),
            models.Index(fields=['role', 'is_active'], name='idx_user_role_active'),
        ]


def document_upload_path(instance, filename):
    """Generate upload path for documents"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('documents', filename)


class Document(models.Model):
    """Document model with optimized indexes for high-volume queries"""
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Review', 'In Review'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    document_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=255)
    original_filename = models.CharField(max_length=255)
    file = models.FileField(upload_to=document_upload_path)
    file_type = models.CharField(max_length=100)
    file_size = models.BigIntegerField()
    mime_type = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_documents')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_documents')
    category = models.CharField(max_length=100, blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    version = models.IntegerField(default=1)
    is_deleted = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    archived_at = models.DateTimeField(null=True, blank=True)
    archived_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='archived_documents')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'documents'
        ordering = ['-created_at']
        indexes = [
            # Single column indexes
            models.Index(fields=['owner'], name='idx_doc_owner'),
            models.Index(fields=['status'], name='idx_doc_status'),
            models.Index(fields=['is_deleted'], name='idx_doc_deleted'),
            models.Index(fields=['is_archived'], name='idx_doc_archived'),
            models.Index(fields=['created_at'], name='idx_doc_created'),
            models.Index(fields=['updated_at'], name='idx_doc_updated'),
            models.Index(fields=['category'], name='idx_doc_category'),
            models.Index(fields=['file_type'], name='idx_doc_filetype'),
            models.Index(fields=['document_id'], name='idx_doc_uuid'),
            
            # Composite indexes (multiple columns) - CRITICAL FOR PERFORMANCE
            models.Index(fields=['owner', 'is_deleted', 'is_archived'], name='idx_doc_owner_flags'),
            models.Index(fields=['status', 'is_deleted', 'is_archived'], name='idx_doc_status_flags'),
            models.Index(fields=['is_deleted', 'is_archived', 'created_at'], name='idx_doc_flags_date'),
            models.Index(fields=['owner', 'status'], name='idx_doc_owner_status'),
            models.Index(fields=['category', 'status'], name='idx_doc_cat_status'),
        ]


class DocumentHistory(models.Model):
    """Track document changes with optimized indexes"""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=50)
    changed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    old_status = models.CharField(max_length=50, blank=True, null=True)
    new_status = models.CharField(max_length=50, blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document.name} - {self.action}"

    class Meta:
        db_table = 'document_history'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['document'], name='idx_history_doc'),
            models.Index(fields=['changed_by'], name='idx_history_user'),
            models.Index(fields=['created_at'], name='idx_history_created'),
            models.Index(fields=['document', 'created_at'], name='idx_history_doc_date'),
            models.Index(fields=['action'], name='idx_history_action'),
        ]


class DocumentShare(models.Model):
    """Share documents with optimized indexes"""
    PERMISSION_CHOICES = [
        ('view', 'View'),
        ('edit', 'Edit'),
    ]

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='shares')
    shared_with = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_documents')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents_shared')
    permission = models.CharField(max_length=50, choices=PERMISSION_CHOICES, default='view')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document.name} shared with {self.shared_with.email}"

    class Meta:
        db_table = 'document_shares'
        unique_together = ['document', 'shared_with']
        indexes = [
            models.Index(fields=['shared_with'], name='idx_share_recipient'),
            models.Index(fields=['document'], name='idx_share_doc'),
            models.Index(fields=['shared_by'], name='idx_share_sender'),
            models.Index(fields=['shared_with', 'permission'], name='idx_share_user_perm'),
            models.Index(fields=['created_at'], name='idx_share_created'),
        ]


class Notification(models.Model):
    """Notification model with optimized indexes for real-time queries"""
    TYPE_CHOICES = [
        ('document_upload', 'Document Upload'),
        ('status_change', 'Status Change'),
        ('document_shared', 'Document Shared'),
        ('system', 'System'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    document = models.ForeignKey(Document, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    related_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='related_notifications')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.email}"

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user'], name='idx_notif_user'),
            models.Index(fields=['is_read'], name='idx_notif_read'),
            models.Index(fields=['created_at'], name='idx_notif_created'),
            models.Index(fields=['user', 'is_read'], name='idx_notif_user_read'),
            models.Index(fields=['user', 'created_at'], name='idx_notif_user_date'),
            models.Index(fields=['type'], name='idx_notif_type'),
        ]


class ChatMessage(models.Model):
    """Chat message model with optimized indexes"""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chat_messages', null=True, blank=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.email} at {self.created_at}"

    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['sender'], name='idx_chat_sender'),
            models.Index(fields=['receiver'], name='idx_chat_receiver'),
            models.Index(fields=['document'], name='idx_chat_doc'),
            models.Index(fields=['is_read'], name='idx_chat_read'),
            models.Index(fields=['created_at'], name='idx_chat_created'),
            models.Index(fields=['sender', 'receiver'], name='idx_chat_conversation'),
            models.Index(fields=['receiver', 'is_read'], name='idx_chat_unread'),
        ]
