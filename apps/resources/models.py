import uuid
import os
import magic
from django.db import models
from django.core.exceptions import ValidationError
from django.conf import settings
from pgvector.django import VectorField, HnswIndex
from apps.curriculum.models import Subject

def validate_file_size(value):
    filesize = value.size
    
    # 25MB Limit Check
    if filesize > 26214400:
        raise ValidationError("The maximum file size that can be uploaded is 25MB")
    else:
        return value

def validate_file_extension(value):
    ext = os.path.splitext(value.name)[1]  # [0] returns path+filename
    valid_extensions = ['.pdf', '.docx']
    if not ext.lower() in valid_extensions:
        raise ValidationError('Unsupported file extension. Allowed extensions are: .pdf, .docx')

def validate_file_content(value):
    """
    Validator to check file content (magic bytes) to ensure it's a PDF or Word document.
    Reads the first 1024 bytes and resets the file pointer.
    """
    try:
        # Read the first 1024 bytes for MIME type detection
        file_content = value.file.read(1024)
        value.file.seek(0)  # Reset pointer to the start of the file for subsequent operations

        # Detect MIME type from buffer using python-magic
        mime = magic.from_buffer(file_content, mime=True)
        
        allowed_mimes = [
            'application/pdf',
            'application/msword',  # .doc
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',  # .docx
        ]
        
        if mime not in allowed_mimes:
            raise ValidationError(
                f"File content security check failed. Detected MIME type '{mime}' is not allowed. "
                "Only PDF and Word documents are permitted."
            )
    except Exception as e:
        if isinstance(e, ValidationError):
            raise e
        raise ValidationError(f"Error validating file content: {str(e)}")

def resource_directory_path(instance, filename):
    # split extension
    ext = os.path.splitext(filename)[1]
    # use uuid for filename to sanitize and prevent collisions
    new_filename = f"{uuid.uuid4()}{ext}"
    # file will be uploaded to MEDIA_ROOT/resources/subject_code/new_filename
    return f"resources/{instance.subject.code}/{new_filename}"

class Resource(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    file = models.FileField(
        upload_to=resource_directory_path, 
        validators=[validate_file_size, validate_file_extension, validate_file_content]
    )
    file_hash = models.CharField(max_length=64, unique=True, db_index=True, blank=True, help_text="SHA-256 hash of the file content")
    
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='resources')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='uploaded_resources')
    
    file_size = models.PositiveIntegerField(editable=False, null=True, blank=True)
    file_type = models.CharField(max_length=10, editable=False, blank=True)
    
    extracted_text = models.TextField(blank=True, null=True, help_text="Temporarily stored extracted text")
    EXTRACTION_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed')
    ]
    extraction_status = models.CharField(max_length=20, choices=EXTRACTION_STATUS_CHOICES, default='PENDING')
    
    summary = models.TextField(blank=True, null=True, help_text="AI generated summary (5 sentences)")
    tags = models.JSONField(blank=True, null=True, default=list, help_text="AI generated tags (5-10)")

    # Moderation tracking
    is_flagged = models.BooleanField(default=False, help_text="True if AI flagged the content for review")
    MODERATION_STATUS_CHOICES = [
        ('NONE', 'None'),
        ('PENDING', 'Pending Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    moderation_status = models.CharField(max_length=20, choices=MODERATION_STATUS_CHOICES, default='NONE')
    moderation_reason = models.TextField(blank=True, null=True, help_text="Reason for flagging")
    
    # Rating Aggregations dynamically tracked
    average_rating = models.FloatField(default=0.0, help_text="Cached average score across all ratings")
    total_ratings = models.IntegerField(default=0, help_text="Total number of reviews")
    
    # Semantic Search Array
    embedding = VectorField(dimensions=768, blank=True, null=True, help_text="Gemini generated semantic embedding")

    # Teacher / Admin Verification
    is_official = models.BooleanField(default=False, help_text="True if uploaded directly by an official Teacher/Admin")
    verified_teachers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='verified_resources',
        limit_choices_to={'role': 'TEACHER'}
    )
    verification_date = models.DateTimeField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        app_label = 'resources'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['extraction_status', 'is_active']),
            models.Index(
                fields=['id'],
                name='resource_active_idx',
                condition=models.Q(extraction_status='COMPLETED', is_active=True)
            ),
            HnswIndex(
                name='resource_embedding_idx',
                fields=['embedding'],
                m=16,
                ef_construction=128,
                opclasses=['vector_cosine_ops']
            )
        ]

    def save(self, *args, **kwargs):
        if self.file:
            if not self.file_size:
                try:
                    self.file_size = self.file.size
                except Exception:
                    pass
            if not self.file_type:
                self.file_type = os.path.splitext(self.file.name)[1].lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.subject.code})"

from .interactions import Rating, Comment
