from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Document, DocumentHistory, DocumentShare, Notification, ChatMessage
from .validators import validate_file_upload

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    profile_picture_url = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'organization', 'role', 'profile_picture', 'profile_picture_url', 'created_at']
        read_only_fields = ['id', 'created_at', 'profile_picture_url']
    
    def get_profile_picture_url(self, obj):
        if obj.profile_picture:
            try:
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(obj.profile_picture.url)
            except Exception as e:
                # If file doesn't exist or any other error, return None
                return None
        return None


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'full_name', 'organization']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['email'],  # Use email as username
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data['full_name'],
            organization=validated_data.get('organization', '')
        )
        return user


class DocumentHistorySerializer(serializers.ModelSerializer):
    """Serializer for Document History"""
    changed_by_name = serializers.CharField(source='changed_by.full_name', read_only=True)

    class Meta:
        model = DocumentHistory
        fields = ['id', 'action', 'changed_by', 'changed_by_name', 'old_status', 'new_status', 'comment', 'created_at']
        read_only_fields = ['id', 'created_at']


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer for Document model"""
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id', 'document_id', 'name', 'original_filename', 'file', 'file_url',
            'file_type', 'file_size', 'mime_type', 'description', 'status',
            'owner', 'owner_name', 'owner_email', 'uploaded_by', 'uploaded_by_name',
            'category', 'tags', 'version', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'document_id', 'file_size', 'file_type', 'mime_type', 'created_at', 'updated_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None


class DocumentUploadSerializer(serializers.ModelSerializer):
    """Serializer for document upload with enhanced security validation"""
    file = serializers.FileField(required=True, validators=[validate_file_upload])

    class Meta:
        model = Document
        fields = ['name', 'file', 'description', 'category', 'tags', 'status']

    def validate_file(self, value):
        """Validate file type and size"""
        # Check file size (10MB limit)
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size cannot exceed 10MB")

        # Check file type
        allowed_types = [
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.ms-powerpoint',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            'image/jpeg',
            'image/png',
            'image/gif',
            'text/plain',
            'text/csv',
        ]

        if value.content_type not in allowed_types:
            raise serializers.ValidationError("File type not allowed")

        return value

    def create(self, validated_data):
        file = validated_data['file']
        user = self.context['request'].user

        # Extract file information
        file_extension = file.name.split('.')[-1].upper()

        document = Document.objects.create(
            name=validated_data.get('name', file.name),
            original_filename=file.name,
            file=file,
            file_type=file_extension,
            file_size=file.size,
            mime_type=file.content_type,
            description=validated_data.get('description', ''),
            status=validated_data.get('status', 'Pending'),
            category=validated_data.get('category', ''),
            tags=validated_data.get('tags', None),
            owner=user,
            uploaded_by=user
        )

        # Create history entry
        DocumentHistory.objects.create(
            document=document,
            action='created',
            changed_by=user,
            new_status=document.status
        )

        return document


class DocumentUpdateSerializer(serializers.ModelSerializer):
    """Serializer for document updates"""
    class Meta:
        model = Document
        fields = ['name', 'description', 'category', 'tags', 'status']


class DocumentStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating document status"""
    status = serializers.ChoiceField(choices=Document.STATUS_CHOICES)
    comment = serializers.CharField(required=False, allow_blank=True)

    def update(self, instance, validated_data):
        old_status = instance.status
        new_status = validated_data['status']
        comment = validated_data.get('comment', '')

        instance.status = new_status
        instance.save()

        # Create history entry
        DocumentHistory.objects.create(
            document=instance,
            action='status_changed',
            changed_by=self.context['request'].user,
            old_status=old_status,
            new_status=new_status,
            comment=comment
        )

        return instance


class DocumentShareSerializer(serializers.ModelSerializer):
    """Serializer for Document Share"""
    shared_with_name = serializers.CharField(source='shared_with.full_name', read_only=True)
    shared_by_name = serializers.CharField(source='shared_by.full_name', read_only=True)

    class Meta:
        model = DocumentShare
        fields = ['id', 'document', 'shared_with', 'shared_with_name', 'shared_by', 'shared_by_name', 'permission', 'created_at']
        read_only_fields = ['id', 'shared_by', 'created_at']


# Admin Serializers
class AdminUserSerializer(serializers.ModelSerializer):
    """Serializer for admin user management"""
    document_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'organization', 
            'role', 'is_active', 'date_joined', 'last_login', 
            'created_at', 'updated_at', 'document_count'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'created_at', 'updated_at']
    
    def get_document_count(self, obj):
        return obj.owned_documents.filter(is_deleted=False).count()


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating users (admin only)"""
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'full_name', 'organization', 'role']
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data.get('username', validated_data['email']),
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data['full_name'],
            organization=validated_data.get('organization', ''),
            role=validated_data.get('role', 'user')
        )
        return user


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating users (admin only)"""
    password = serializers.CharField(write_only=True, required=False, min_length=8)
    
    class Meta:
        model = User
        fields = ['email', 'full_name', 'organization', 'role', 'is_active', 'password']
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if password:
            instance.set_password(password)
        
        instance.save()
        return instance


class AdminDocumentSerializer(serializers.ModelSerializer):
    """Serializer for admin document management (includes all users' documents)"""
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = [
            'id', 'document_id', 'name', 'original_filename', 'file_url',
            'file_type', 'file_size', 'description', 'status',
            'owner', 'owner_name', 'owner_email', 
            'uploaded_by', 'uploaded_by_name',
            'category', 'version', 'is_deleted',
            'created_at', 'updated_at'
        ]
    
    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None



class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model"""
    document_name = serializers.CharField(source='document.name', read_only=True)
    document_id = serializers.IntegerField(source='document.id', read_only=True)
    related_user_name = serializers.CharField(source='related_user.full_name', read_only=True)
    related_user_email = serializers.CharField(source='related_user.email', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'type', 'title', 'message', 'document', 'document_name', 
            'document_id', 'related_user', 'related_user_name', 'related_user_email',
            'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']



class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for Chat Message model"""
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    sender_email = serializers.CharField(source='sender.email', read_only=True)
    sender_role = serializers.CharField(source='sender.role', read_only=True)
    sender_profile_picture = serializers.SerializerMethodField()
    receiver_name = serializers.CharField(source='receiver.full_name', read_only=True)
    document_name = serializers.CharField(source='document.name', read_only=True)
    
    def get_sender_profile_picture(self, obj):
        """Get sender's profile picture URL"""
        if obj.sender and obj.sender.profile_picture:
            return obj.sender.profile_picture.url
        return None
    
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'document', 'document_name', 'sender', 'sender_name', 
            'sender_email', 'sender_role', 'sender_profile_picture', 'receiver', 'receiver_name',
            'message', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'sender', 'created_at']
