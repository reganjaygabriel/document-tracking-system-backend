from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Document, DocumentHistory, DocumentShare


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'full_name', 'organization', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    search_fields = ['email', 'full_name', 'organization']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'organization')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['name', 'file_type', 'status', 'owner', 'file_size', 'created_at']
    list_filter = ['status', 'file_type', 'created_at', 'is_deleted']
    search_fields = ['name', 'original_filename', 'description', 'owner__email']
    readonly_fields = ['document_id', 'file_size', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Document Info', {
            'fields': ('document_id', 'name', 'original_filename', 'file', 'file_type', 'file_size', 'mime_type')
        }),
        ('Content', {
            'fields': ('description', 'category', 'tags')
        }),
        ('Status & Ownership', {
            'fields': ('status', 'owner', 'uploaded_by', 'version')
        }),
        ('Metadata', {
            'fields': ('is_deleted', 'created_at', 'updated_at')
        }),
    )


@admin.register(DocumentHistory)
class DocumentHistoryAdmin(admin.ModelAdmin):
    list_display = ['document', 'action', 'changed_by', 'old_status', 'new_status', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['document__name', 'changed_by__email', 'comment']
    readonly_fields = ['created_at']
    ordering = ['-created_at']


@admin.register(DocumentShare)
class DocumentShareAdmin(admin.ModelAdmin):
    list_display = ['document', 'shared_with', 'shared_by', 'permission', 'created_at']
    list_filter = ['permission', 'created_at']
    search_fields = ['document__name', 'shared_with__email', 'shared_by__email']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
