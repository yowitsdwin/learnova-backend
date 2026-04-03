import uuid
from django.db import models

class Program(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True, db_index=True)
    description = models.TextField(blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'curriculum'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"

class Subject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True, db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    year_level = models.PositiveSmallIntegerField(null=True, blank=True)
    semester = models.PositiveSmallIntegerField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    programs = models.ManyToManyField(
        Program, 
        through='ProgramSubject', 
        related_name='subjects'
    )

    class Meta:
        app_label = 'curriculum'
        ordering = ['code']
        indexes = [
            models.Index(fields=['year_level', 'semester']),
        ]

    def __str__(self):
        return f"{self.code} - {self.title}"

class ProgramSubject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='program_subjects')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='program_subjects', db_index=True)
    is_core = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'curriculum'
        unique_together = ('program', 'subject')
        
    def __str__(self):
        return f"{self.program.code} - {self.subject.code}"
