from rest_framework import viewsets, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, Sum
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


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login user"""
    from django.contrib.auth import authenticate
    
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({
            'success': False,
            'error': 'Email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Authenticate user
    user = authenticate(username=email, password=password)
    
    if user is None:
        return Response({
            'success': False,
            'error': 'Invalid email or password'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'success': True,
        'message': 'Login successful',
        'token': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserSerializer(user).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """Get current user profile"""
    serializer = UserSerializer(request.user)
    return Response({
        'success': True,
        'user': serializer.data
    })


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Update user profile"""
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True)
    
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


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Document CRUD operations"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get documents based on user role"""
        user = self.request.user
        queryset = Document.objects.filter(is_deleted=False)
        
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
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        document = serializer.save()
        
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
        """Soft delete document"""
        instance = self.get_object()
        
        # Check permissions
        if request.user.role != 'admin' and instance.owner != request.user:
            return Response({
                'success': False,
                'error': 'You do not have permission to delete this document'
            }, status=status.HTTP_403_FORBIDDEN)
        
        instance.is_deleted = True
        instance.save()
        
        # Create history entry
        DocumentHistory.objects.create(
            document=instance,
            action='deleted',
            changed_by=request.user
        )
        
        return Response({
            'success': True,
            'message': 'Document deleted successfully'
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
