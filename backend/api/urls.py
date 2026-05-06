from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

router = DefaultRouter()
router.register(r'documents', views.DocumentViewSet, basename='document')

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', views.register, name='register'),
    path('auth/admin/register/', views.admin_register, name='admin_register'),
    path('auth/login/', views.login, name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', views.get_profile, name='profile'),
    path('auth/profile/', views.update_profile, name='update_profile'),
    path('auth/profile/picture/', views.upload_profile_picture, name='upload_profile_picture'),
    path('auth/profile/picture/delete/', views.delete_profile_picture, name='delete_profile_picture'),
    
    # Health check
    path('health/', views.health_check, name='health_check'),
    
    # Admin endpoints
    path('admin/statistics/', views.admin_statistics, name='admin_statistics'),
    path('admin/users/', views.admin_users_list, name='admin_users_list'),
    path('admin/users/create/', views.admin_create_user, name='admin_create_user'),
    path('admin/users/<int:user_id>/', views.admin_get_user, name='admin_get_user'),
    path('admin/users/<int:user_id>/update/', views.admin_update_user, name='admin_update_user'),
    path('admin/users/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),
    path('admin/documents/', views.admin_all_documents, name='admin_all_documents'),
    path('admin/documents/<int:document_id>/status/', views.admin_update_document_status, name='admin_update_document_status'),
    path('admin/documents/<int:document_id>/delete/', views.admin_delete_document, name='admin_delete_document'),
    path('admin/documents/archived/', views.admin_archived_documents, name='admin_archived_documents'),
    path('admin/documents/<int:document_id>/restore/', views.admin_restore_document, name='admin_restore_document'),
    path('admin/documents/<int:document_id>/permanent-delete/', views.admin_permanently_delete_document, name='admin_permanently_delete_document'),
    
    # User archive endpoints
    path('documents/archived/', views.user_archived_documents, name='user_archived_documents'),
    path('documents/<int:document_id>/restore/', views.user_restore_document, name='user_restore_document'),
    path('documents/<int:document_id>/permanent-delete/', views.user_permanently_delete_document, name='user_permanently_delete_document'),
    
    # Notification endpoints
    path('notifications/', views.get_notifications, name='get_notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/read-all/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('notifications/<int:notification_id>/delete/', views.delete_notification, name='delete_notification'),
    
    # Chat endpoints
    path('chat/messages/', views.get_chat_messages, name='get_chat_messages'),
    path('chat/send/', views.send_chat_message, name='send_chat_message'),
    path('chat/mark-read/', views.mark_chat_messages_read, name='mark_chat_messages_read'),
    path('chat/conversations/', views.get_chat_conversations, name='get_chat_conversations'),
    path('chat/available-users/', views.get_available_users, name='get_available_users'),
    
    # User profile endpoints
    path('users/<int:user_id>/profile/', views.get_user_profile, name='get_user_profile'),
    
    # Document routes (from router)
    path('', include(router.urls)),
]
