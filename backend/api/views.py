from rest_framework import viewsets, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, Sum
from django_ratelimit.decorators import ratelimit
from .models import Document, DocumentHistory, DocumentShare
from .serializers import (
    UserSerializer, UserRegistrationSerializer, DocumentSerializer,
    DocumentUploadSerializer, DocumentUpdateSerializer, DocumentStatusUpdateSerializer,
    DocumentHistorySerializer, DocumentShareSerializer
)

User = get_user_model()


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Register a new user"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'User registered successfully',
            'token': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@ratelimit(key='ip', rate='5/m', method='POST', block=True)
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login user with rate limiting and account lockout protection"""
    from django.contrib.auth import authenticate
    
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({
            'success': False,
            'error': 'Email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(email=email)
        
        # Check if account is locked
        if user.is_account_locked():
            return Response({
                'success': False,
                'error': 'Account temporarily locked due to multiple failed login attempts. Please try again in 30 minutes.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Authenticate user
        auth_user = authenticate(username=email, password=password)
        
        if auth_user is None:
            # Increment failed attempts
            user.increment_failed_login()
            
            remaining = 5 - user.failed_login_attempts
            if remaining > 0:
                return Response({
                    'success': False,
                    'error': f'Invalid email or password. {remaining} attempt(s) remaining before account lockout.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            else:
                return Response({
                    'success': False,
                    'error': 'Account locked due to multiple failed attempts. Please try again in 30 minutes.'
                }, status=status.HTTP_403_FORBIDDEN)
        
        # Success - reset failed attempts
        user.reset_failed_login()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(auth_user)
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'token': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(auth_user).data
        })
        
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Invalid email or password'
        }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """Get current user profile"""
    serializer = UserSerializer(request.user, context={'request': request})
    return Response({
        'success': True,
        'user': serializer.data
    })


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Update user profile"""
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True, context={'request': request})
    
    if serializer.is_valid():
        serializer.save()
        return Response({
            'success': True,
            'message': 'Profile updated successfully',
            'user': serializer.data
        })
    
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_profile_picture(request):
    """Upload or update profile picture"""
    user = request.user
    
    if 'profile_picture' not in request.FILES:
        return Response({
            'success': False,
            'error': 'No profile picture provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Delete old profile picture if exists
    if user.profile_picture:
        user.profile_picture.delete()
    
    # Save new profile picture
    user.profile_picture = request.FILES['profile_picture']
    user.save()
    
    serializer = UserSerializer(user, context={'request': request})
    
    return Response({
        'success': True,
        'message': 'Profile picture uploaded successfully',
        'user': serializer.data
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_profile_picture(request):
    """Delete profile picture"""
    user = request.user
    
    if user.profile_picture:
        user.profile_picture.delete()
        user.save()
    
    serializer = UserSerializer(user, context={'request': request})
    
    return Response({
        'success': True,
        'message': 'Profile picture deleted successfully',
        'user': serializer.data
    })


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Document CRUD operations"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get documents based on user role"""
        user = self.request.user
        # Exclude both deleted and archived documents from regular list
        queryset = Document.objects.filter(is_deleted=False, is_archived=False)
        
        # Non-admin users can only see their own documents
        if user.role != 'admin':
            queryset = queryset.filter(Q(owner=user) | Q(shares__shared_with=user))
        
        # Apply filters
        status_filter = self.request.query_params.get('status')
        category_filter = self.request.query_params.get('category')
        search = self.request.query_params.get('search')
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        if category_filter:
            queryset = queryset.filter(category=category_filter)
        
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search) |
                Q(original_filename__icontains=search)
            )
        
        return queryset.distinct()
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return DocumentUploadSerializer
        elif self.action in ['update', 'partial_update']:
            return DocumentUpdateSerializer
        return DocumentSerializer
    
    def list(self, request, *args, **kwargs):
        """List all documents with custom response format"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'success': True,
            'documents': serializer.data,
            'count': queryset.count()
        })
    
    def create(self, request, *args, **kwargs):
        """Upload a new document"""
        from .models import Notification
        
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        document = serializer.save()
        
        # Create notifications for all admins
        admin_users = User.objects.filter(role='admin', is_active=True)
        for admin in admin_users:
            Notification.objects.create(
                user=admin,
                type='document_upload',
                title='New Document Uploaded',
                message=f'{request.user.full_name} uploaded "{document.name}"',
                document=document,
                related_user=request.user
            )
        
        return Response({
            'success': True,
            'message': 'Document uploaded successfully',
            'document': DocumentSerializer(document, context={'request': request}).data
        }, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
        """Update document"""
        instance = self.get_object()
        
        # Check permissions
        if request.user.role != 'admin' and instance.owner != request.user:
            return Response({
                'success': False,
                'error': 'You do not have permission to update this document'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'success': True,
            'message': 'Document updated successfully',
            'document': DocumentSerializer(instance, context={'request': request}).data
        })
    
    def destroy(self, request, *args, **kwargs):
        """Archive document instead of deleting"""
        from django.utils import timezone
        
        instance = self.get_object()
        
        # Check permissions
        if request.user.role != 'admin' and instance.owner != request.user:
            return Response({
                'success': False,
                'error': 'You do not have permission to delete this document'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Archive the document instead of deleting
        instance.is_archived = True
        instance.archived_at = timezone.now()
        instance.archived_by = request.user
        instance.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=instance,
            action='archived',
            changed_by=request.user,
            comment='Document archived by user'
        )
        
        return Response({
            'success': True,
            'message': 'Document moved to archive successfully'
        })
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Update document status"""
        document = self.get_object()
        serializer = DocumentStatusUpdateSerializer(
            document,
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Document status updated successfully',
                'document': DocumentSerializer(document, context={'request': request}).data
            })
        
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Get document history"""
        document = self.get_object()
        history = DocumentHistory.objects.filter(document=document)
        serializer = DocumentHistorySerializer(history, many=True)
        
        return Response({
            'success': True,
            'history': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get document statistics"""
        user = request.user
        
        if user.role == 'admin':
            queryset = Document.objects.filter(is_deleted=False)
        else:
            queryset = Document.objects.filter(owner=user, is_deleted=False)
        
        stats = queryset.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='Pending')),
            approved=Count('id', filter=Q(status='Approved')),
            rejected=Count('id', filter=Q(status='Rejected')),
            in_review=Count('id', filter=Q(status='In Review')),
            total_size=Sum('file_size')
        )
        
        # Calculate percentages for status distribution
        total = stats['total'] or 1  # Avoid division by zero
        status_distribution = [
            {
                'name': 'Approved',
                'count': stats['approved'] or 0,
                'percentage': round((stats['approved'] or 0) / total * 100, 1),
                'color': 'bg-green-500'
            },
            {
                'name': 'Pending',
                'count': stats['pending'] or 0,
                'percentage': round((stats['pending'] or 0) / total * 100, 1),
                'color': 'bg-yellow-500'
            },
            {
                'name': 'In Review',
                'count': stats['in_review'] or 0,
                'percentage': round((stats['in_review'] or 0) / total * 100, 1),
                'color': 'bg-blue-500'
            },
            {
                'name': 'Rejected',
                'count': stats['rejected'] or 0,
                'percentage': round((stats['rejected'] or 0) / total * 100, 1),
                'color': 'bg-red-500'
            }
        ]
        
        return Response({
            'success': True,
            'stats': {
                'total': stats['total'] or 0,
                'pending': stats['pending'] or 0,
                'approved': stats['approved'] or 0,
                'rejected': stats['rejected'] or 0,
                'in_review': stats['in_review'] or 0,
                'total_size': stats['total_size'] or 0,
                'status_distribution': status_distribution
            }
        })
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download document file"""
        document = self.get_object()
        
        # Check permissions
        if request.user.role != 'admin' and document.owner != request.user:
            # Check if document is shared with user
            if not DocumentShare.objects.filter(document=document, shared_with=request.user).exists():
                return Response({
                    'success': False,
                    'error': 'You do not have permission to download this document'
                }, status=status.HTTP_403_FORBIDDEN)
        
        from django.http import FileResponse
        import os
        
        if not document.file:
            return Response({
                'success': False,
                'error': 'File not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        file_path = document.file.path
        if not os.path.exists(file_path):
            return Response({
                'success': False,
                'error': 'File not found on server'
            }, status=status.HTTP_404_NOT_FOUND)
        
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Disposition'] = f'attachment; filename="{document.original_filename}"'
        return response


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint"""
    return Response({
        'status': 'ok',
        'message': 'Document Tracking API is running'
    })


# ============================================
# ADMIN VIEWS
# ============================================

from .permissions import IsAdmin
from .serializers import (
    AdminUserSerializer, AdminUserCreateSerializer, AdminUserUpdateSerializer,
    AdminDocumentSerializer
)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_statistics(request):
    """Get system-wide statistics (admin only)"""
    stats = {
        'total_users': User.objects.count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'admin_users': User.objects.filter(role='admin').count(),
        'regular_users': User.objects.filter(role='user').count(),
        'total_documents': Document.objects.filter(is_deleted=False).count(),
        'total_storage': Document.objects.filter(is_deleted=False).aggregate(Sum('file_size'))['file_size__sum'] or 0,
        'documents_by_status': {
            'pending': Document.objects.filter(status='Pending', is_deleted=False).count(),
            'approved': Document.objects.filter(status='Approved', is_deleted=False).count(),
            'rejected': Document.objects.filter(status='Rejected', is_deleted=False).count(),
            'in_review': Document.objects.filter(status='In Review', is_deleted=False).count(),
        }
    }
    
    # Calculate status distribution
    total_docs = stats['total_documents'] or 1
    status_distribution = [
        {
            'name': 'Approved',
            'count': stats['documents_by_status']['approved'],
            'percentage': round(stats['documents_by_status']['approved'] / total_docs * 100, 1)
        },
        {
            'name': 'Pending',
            'count': stats['documents_by_status']['pending'],
            'percentage': round(stats['documents_by_status']['pending'] / total_docs * 100, 1)
        },
        {
            'name': 'In Review',
            'count': stats['documents_by_status']['in_review'],
            'percentage': round(stats['documents_by_status']['in_review'] / total_docs * 100, 1)
        },
        {
            'name': 'Rejected',
            'count': stats['documents_by_status']['rejected'],
            'percentage': round(stats['documents_by_status']['rejected'] / total_docs * 100, 1)
        }
    ]
    
    stats['status_distribution'] = status_distribution
    
    return Response({
        'success': True,
        'stats': stats
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_users_list(request):
    """List all users (admin only)"""
    users = User.objects.all().order_by('-date_joined')
    
    # Apply filters
    search = request.query_params.get('search')
    role_filter = request.query_params.get('role')
    is_active = request.query_params.get('is_active')
    
    if search:
        users = users.filter(
            Q(email__icontains=search) |
            Q(full_name__icontains=search) |
            Q(username__icontains=search)
        )
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    if is_active is not None:
        users = users.filter(is_active=is_active.lower() == 'true')
    
    serializer = AdminUserSerializer(users, many=True)
    
    return Response({
        'success': True,
        'users': serializer.data,
        'count': users.count()
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_create_user(request):
    """Create new user (admin only)"""
    serializer = AdminUserCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        return Response({
            'success': True,
            'message': 'User created successfully',
            'user': AdminUserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_get_user(request, user_id):
    """Get user details (admin only)"""
    try:
        user = User.objects.get(id=user_id)
        serializer = AdminUserSerializer(user)
        
        return Response({
            'success': True,
            'user': serializer.data
        })
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request, user_id):
    """Get user profile (accessible to all authenticated users)"""
    try:
        user = User.objects.get(id=user_id)
        
        # Return basic profile information
        profile_data = {
            'id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'role': user.role,
            'is_active': user.is_active,
            'date_joined': user.date_joined,
            'profile_picture': user.profile_picture.url if user.profile_picture else None
        }
        
        return Response({
            'success': True,
            'user': profile_data
        })
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_update_user(request, user_id):
    """Update user (admin only)"""
    try:
        user = User.objects.get(id=user_id)
        serializer = AdminUserUpdateSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'User updated successfully',
                'user': AdminUserSerializer(user).data
            })
        
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_delete_user(request, user_id):
    """Delete user (admin only)"""
    try:
        user = User.objects.get(id=user_id)
        
        # Prevent deleting yourself
        if user.id == request.user.id:
            return Response({
                'success': False,
                'error': 'You cannot delete your own account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Soft delete - deactivate instead of deleting
        user.is_active = False
        user.save()
        
        return Response({
            'success': True,
            'message': 'User deactivated successfully'
        })
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_all_documents(request):
    """Get all documents from all users (admin only)"""
    documents = Document.objects.filter(is_deleted=False, is_archived=False).order_by('-created_at')
    
    # Apply filters
    search = request.query_params.get('search')
    status_filter = request.query_params.get('status')
    owner_filter = request.query_params.get('owner')
    category_filter = request.query_params.get('category')
    
    if search:
        documents = documents.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search) |
            Q(original_filename__icontains=search)
        )
    
    if status_filter:
        documents = documents.filter(status=status_filter)
    
    if owner_filter:
        documents = documents.filter(owner_id=owner_filter)
    
    if category_filter:
        documents = documents.filter(category=category_filter)
    
    serializer = AdminDocumentSerializer(documents, many=True, context={'request': request})
    
    return Response({
        'success': True,
        'documents': serializer.data,
        'count': documents.count()
    })


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_update_document_status(request, document_id):
    """Update document status (admin only)"""
    try:
        document = Document.objects.get(id=document_id, is_deleted=False)
        old_status = document.status
        new_status = request.data.get('status')
        comment = request.data.get('comment', '')
        
        if not new_status:
            return Response({
                'success': False,
                'error': 'Status is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        document.status = new_status
        document.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=document,
            action='status_changed',
            changed_by=request.user,
            old_status=old_status,
            new_status=new_status,
            comment=comment
        )
        
        return Response({
            'success': True,
            'message': 'Document status updated successfully',
            'document': AdminDocumentSerializer(document, context={'request': request}).data
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Document not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_delete_document(request, document_id):
    """Archive document instead of deleting (admin only)"""
    try:
        from django.utils import timezone
        
        document = Document.objects.get(id=document_id)
        document.is_archived = True
        document.archived_at = timezone.now()
        document.archived_by = request.user
        document.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=document,
            action='archived',
            changed_by=request.user,
            comment='Document archived by admin'
        )
        
        return Response({
            'success': True,
            'message': 'Document archived successfully'
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Document not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_archived_documents(request):
    """Get all archived documents (admin only)"""
    documents = Document.objects.filter(is_archived=True).order_by('-archived_at')
    
    # Apply filters
    search = request.query_params.get('search', '')
    status_filter = request.query_params.get('status', '')
    category_filter = request.query_params.get('category', '')
    
    if search:
        documents = documents.filter(
            models.Q(name__icontains=search) |
            models.Q(original_filename__icontains=search) |
            models.Q(owner__full_name__icontains=search) |
            models.Q(owner__email__icontains=search)
        )
    
    if status_filter:
        documents = documents.filter(status=status_filter)
    
    if category_filter:
        documents = documents.filter(category=category_filter)
    
    serializer = DocumentSerializer(documents, many=True)
    
    return Response({
        'success': True,
        'documents': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_restore_document(request, document_id):
    """Restore archived document (admin only)"""
    try:
        document = Document.objects.get(id=document_id, is_archived=True)
        document.is_archived = False
        document.archived_at = None
        document.archived_by = None
        document.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=document,
            action='restored',
            changed_by=request.user,
            comment='Document restored from archive by admin'
        )
        
        return Response({
            'success': True,
            'message': 'Document restored successfully'
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Archived document not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_permanently_delete_document(request, document_id):
    """Permanently delete archived document (admin only)"""
    try:
        document = Document.objects.get(id=document_id, is_archived=True)
        
        # Delete the actual file
        if document.file:
            document.file.delete()
        
        # Delete the document record
        document.delete()
        
        return Response({
            'success': True,
            'message': 'Document permanently deleted'
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Archived document not found'
        }, status=status.HTTP_404_NOT_FOUND)


# User Archive Endpoints
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_archived_documents(request):
    """Get user's archived documents"""
    documents = Document.objects.filter(
        owner=request.user,
        is_archived=True
    ).order_by('-archived_at')
    
    # Apply filters
    search = request.query_params.get('search', '')
    status_filter = request.query_params.get('status', '')
    category_filter = request.query_params.get('category', '')
    
    if search:
        documents = documents.filter(
            models.Q(name__icontains=search) |
            models.Q(original_filename__icontains=search)
        )
    
    if status_filter:
        documents = documents.filter(status=status_filter)
    
    if category_filter:
        documents = documents.filter(category=category_filter)
    
    serializer = DocumentSerializer(documents, many=True)
    
    return Response({
        'success': True,
        'documents': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_restore_document(request, document_id):
    """Restore user's archived document"""
    try:
        document = Document.objects.get(
            id=document_id,
            owner=request.user,
            is_archived=True
        )
        document.is_archived = False
        document.archived_at = None
        document.archived_by = None
        document.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=document,
            action='restored',
            changed_by=request.user,
            comment='Document restored from archive'
        )
        
        return Response({
            'success': True,
            'message': 'Document restored successfully'
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Archived document not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def user_permanently_delete_document(request, document_id):
    """Permanently delete user's archived document"""
    try:
        document = Document.objects.get(
            id=document_id,
            owner=request.user,
            is_archived=True
        )
        
        # Delete the actual file
        if document.file:
            document.file.delete()
        
        # Delete the document record
        document.delete()
        
        return Response({
            'success': True,
            'message': 'Document permanently deleted'
        })
    except Document.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Archived document not found'
        }, status=status.HTTP_404_NOT_FOUND)



@api_view(['POST'])
@permission_classes([AllowAny])
def admin_register(request):
    """Register a new admin user"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Set role to admin
        user.role = 'admin'
        user.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'Admin registered successfully',
            'token': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)



# ============================================
# NOTIFICATION VIEWS
# ============================================

from .models import Notification
from .serializers import NotificationSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    """Get notifications for current user"""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:50]
    serializer = NotificationSerializer(notifications, many=True)
    
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    
    return Response({
        'success': True,
        'notifications': serializer.data,
        'unread_count': unread_count
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notification_id):
    """Mark a notification as read"""
    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        
        return Response({
            'success': True,
            'message': 'Notification marked as read'
        })
    except Notification.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Notification not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_all_notifications_read(request):
    """Mark all notifications as read for current user"""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return Response({
        'success': True,
        'message': 'All notifications marked as read'
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_notification(request, notification_id):
    """Delete a notification"""
    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        notification.delete()
        
        return Response({
            'success': True,
            'message': 'Notification deleted'
        })
    except Notification.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Notification not found'
        }, status=status.HTTP_404_NOT_FOUND)



# ============================================
# CHAT VIEWS
# ============================================

from .models import ChatMessage
from .serializers import ChatMessageSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_chat_messages(request):
    """Get chat messages for current user"""
    user = request.user
    document_id = request.query_params.get('document_id')
    user_id = request.query_params.get('user_id')
    
    if document_id:
        # Get messages for specific document
        if user.role == 'admin':
            # Admin sees all messages for this document
            messages = ChatMessage.objects.filter(document_id=document_id)
        else:
            # User sees messages they sent or received
            messages = ChatMessage.objects.filter(
                document_id=document_id
            ).filter(
                Q(sender=user) | Q(receiver=user) | Q(receiver__isnull=True)
            )
    elif user_id:
        # Get messages for specific user conversation (both admin and regular users)
        # Only show messages between current user and the specified user
        messages = ChatMessage.objects.filter(
            Q(sender_id=user_id, receiver=user) | Q(sender=user, receiver_id=user_id),
            document__isnull=True
        )
    else:
        # Get all messages for user
        if user.role == 'admin':
            # Admin sees all general chat messages
            messages = ChatMessage.objects.filter(document__isnull=True)
        else:
            # User sees their messages
            messages = ChatMessage.objects.filter(
                Q(sender=user) | Q(receiver=user) | Q(receiver__isnull=True)
            )
    
    serializer = ChatMessageSerializer(messages, many=True)
    
    # Get unread count
    unread_count = ChatMessage.objects.filter(
        receiver=user,
        is_read=False
    ).count()
    
    return Response({
        'success': True,
        'messages': serializer.data,
        'unread_count': unread_count
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_chat_message(request):
    """Send a chat message"""
    user = request.user
    document_id = request.data.get('document_id')
    message_text = request.data.get('message')
    receiver_id = request.data.get('receiver_id')
    
    if not message_text:
        return Response({
            'success': False,
            'error': 'Message is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Determine receiver
    receiver = None
    if receiver_id:
        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            pass
    elif document_id:
        # If user is sending, receiver is admin (any admin)
        # If admin is sending, receiver is document owner
        try:
            document = Document.objects.get(id=document_id)
            if user.role == 'admin':
                receiver = document.owner
            else:
                # Send to any admin
                receiver = User.objects.filter(role='admin', is_active=True).first()
        except Document.DoesNotExist:
            pass
    else:
        # General message without document
        if user.role == 'admin':
            # Admin needs to specify receiver_id for general messages
            pass
        else:
            # User sending general message - send to any admin
            receiver = User.objects.filter(role='admin', is_active=True).first()
    
    # Create message
    chat_message = ChatMessage.objects.create(
        document_id=document_id if document_id else None,
        sender=user,
        receiver=receiver,
        message=message_text
    )
    
    # Create notification for receiver
    if receiver:
        Notification.objects.create(
            user=receiver,
            type='system',
            title='New Message',
            message=f'{user.full_name} sent you a message',
            document_id=document_id if document_id else None,
            related_user=user
        )
    
    serializer = ChatMessageSerializer(chat_message)
    
    return Response({
        'success': True,
        'message': 'Message sent successfully',
        'chat_message': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_chat_messages_read(request):
    """Mark chat messages as read"""
    document_id = request.data.get('document_id')
    user_id = request.data.get('user_id')
    
    if document_id:
        ChatMessage.objects.filter(
            document_id=document_id,
            receiver=request.user,
            is_read=False
        ).update(is_read=True)
    elif user_id:
        # Mark messages from specific user as read
        ChatMessage.objects.filter(
            sender_id=user_id,
            receiver=request.user,
            is_read=False
        ).update(is_read=True)
    else:
        ChatMessage.objects.filter(
            receiver=request.user,
            is_read=False
        ).update(is_read=True)
    
    return Response({
        'success': True,
        'message': 'Messages marked as read'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_chat_conversations(request):
    """Get list of conversations (grouped by document or user)"""
    user = request.user
    
    conversations = []
    
    if user.role == 'admin':
        # Admin sees all conversations
        # Get all unique users who have sent messages
        from django.db.models import Max
        
        # Get conversations with documents
        documents_with_messages = Document.objects.filter(
            chat_messages__isnull=False
        ).distinct()
        
        for doc in documents_with_messages:
            last_message = ChatMessage.objects.filter(document=doc).order_by('-created_at').first()
            unread_count = ChatMessage.objects.filter(
                document=doc,
                receiver=user,
                is_read=False
            ).count()
            
            conversations.append({
                'document_id': doc.id,
                'document_name': doc.name,
                'owner_name': doc.owner.full_name,
                'last_message': last_message.message if last_message else '',
                'last_message_time': last_message.created_at if last_message else doc.created_at,
                'unread_count': unread_count
            })
        
        # Get conversations without documents (general chat)
        # Only show conversations where at least one participant is an admin
        general_messages = ChatMessage.objects.filter(
            Q(document__isnull=True) & (Q(sender__role='admin') | Q(receiver__role='admin'))
        ).values('sender', 'receiver').annotate(
            last_message_time=Max('created_at')
        )
        
        # Track unique conversations (avoid duplicates)
        seen_users = set()
        
        for msg_group in general_messages:
            sender = User.objects.get(id=msg_group['sender'])
            receiver_id = msg_group['receiver']
            
            # Determine the other user in the conversation
            other_user = sender if sender.id != user.id else (User.objects.get(id=receiver_id) if receiver_id else None)
            
            if other_user and other_user.id not in seen_users and other_user.id != user.id:
                seen_users.add(other_user.id)
                
                # Get the last message in this conversation
                last_message = ChatMessage.objects.filter(
                    Q(document__isnull=True) & 
                    (Q(sender=user, receiver=other_user) | Q(sender=other_user, receiver=user))
                ).order_by('-created_at').first()
                
                unread_count = ChatMessage.objects.filter(
                    document__isnull=True,
                    sender=other_user,
                    receiver=user,
                    is_read=False
                ).count()
                
                conversations.append({
                    'document_id': None,
                    'document_name': f'Chat with {other_user.full_name}',
                    'owner_name': other_user.full_name,
                    'last_message': last_message.message if last_message else '',
                    'last_message_time': last_message.created_at if last_message else msg_group['last_message_time'],
                    'unread_count': unread_count,
                    'user_id': other_user.id
                })
    else:
        # User sees only their conversations
        documents = Document.objects.filter(
            Q(chat_messages__sender=user) | Q(chat_messages__receiver=user),
            owner=user
        ).distinct()
        
        for doc in documents:
            last_message = ChatMessage.objects.filter(document=doc).order_by('-created_at').first()
            unread_count = ChatMessage.objects.filter(
                document=doc,
                receiver=user,
                is_read=False
            ).count()
            
            conversations.append({
                'document_id': doc.id,
                'document_name': doc.name,
                'owner_name': doc.owner.full_name,
                'last_message': last_message.message if last_message else '',
                'last_message_time': last_message.created_at if last_message else doc.created_at,
                'unread_count': unread_count
            })
        
        # Check for general chat messages
        general_messages = ChatMessage.objects.filter(
            Q(sender=user) | Q(receiver=user),
            document__isnull=True
        ).order_by('-created_at').first()
        
        if general_messages:
            unread_count = ChatMessage.objects.filter(
                document__isnull=True,
                receiver=user,
                is_read=False
            ).count()
            
            conversations.append({
                'document_id': None,
                'document_name': 'General Chat',
                'owner_name': 'Admin Support',
                'last_message': general_messages.message,
                'last_message_time': general_messages.created_at,
                'unread_count': unread_count
            })
    
    # Sort by last message time
    conversations.sort(key=lambda x: x['last_message_time'], reverse=True)
    
    return Response({
        'success': True,
        'conversations': conversations
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_users(request):
    """Get list of users available for chat (for regular users)"""
    current_user = request.user
    
    # Get all active users except current user
    users = User.objects.filter(is_active=True).exclude(id=current_user.id).order_by('full_name')
    
    user_list = []
    for user in users:
        # Get unread message count from this user
        unread_count = ChatMessage.objects.filter(
            sender=user,
            receiver=current_user,
            is_read=False,
            document__isnull=True
        ).count()
        
        user_list.append({
            'id': user.id,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'unread_count': unread_count
        })
    
    return Response({
        'success': True,
        'users': user_list
    })
