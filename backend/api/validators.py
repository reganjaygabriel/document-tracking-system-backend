"""
File upload validators for security
"""
from django.core.exceptions import ValidationError
import magic


def validate_file_upload(file):
    """
    Validate uploaded file for security
    - Check file size (max 10MB)
    - Verify actual MIME type
    - Block executable files
    - Prevent double extensions
    """
    
    # Maximum file size: 10MB
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    if file.size > MAX_FILE_SIZE:
        raise ValidationError('File size cannot exceed 10MB')
    
    # Allowed MIME types
    ALLOWED_TYPES = [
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
    
    # Verify actual file type (not just extension)
    try:
        file_type = magic.from_buffer(file.read(2048), mime=True)
        file.seek(0)  # Reset file pointer
        
        if file_type not in ALLOWED_TYPES:
            raise ValidationError(f'File type "{file_type}" is not allowed. Only PDF, Word, Excel, PowerPoint, images, and text files are permitted.')
    except Exception as e:
        raise ValidationError(f'Could not verify file type: {str(e)}')
    
    # Check for double extensions (e.g., file.pdf.exe)
    filename = file.name.lower()
    if filename.count('.') > 1:
        raise ValidationError('Files with multiple extensions are not allowed for security reasons')
    
    # Block executable extensions
    BLOCKED_EXTENSIONS = [
        '.exe', '.bat', '.cmd', '.sh', '.ps1', '.vbs', 
        '.js', '.jar', '.app', '.deb', '.rpm', '.msi',
        '.com', '.scr', '.pif', '.gadget', '.application'
    ]
    if any(filename.endswith(ext) for ext in BLOCKED_EXTENSIONS):
        raise ValidationError('Executable files are not allowed for security reasons')
    
    return file
