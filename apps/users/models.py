import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import CustomUserManager

class User(AbstractBaseUser, PermissionsMixin):
    class Meta:
        app_label = 'users'

    ROLE_CHOICES = (
        ('STUDENT', 'Student'),
        ('CONTRIBUTOR', 'Contributor'),
        ('MODERATOR', 'Moderator'),
        ('TEACHER', 'Teacher'),
        ('ADMIN', 'Admin'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STUDENT')
    
    managed_subjects = models.ManyToManyField(
        'curriculum.Subject',
        blank=True,
        related_name='managing_teachers',
        help_text='Subjects this teacher is assigned to manage and verify.'
    )
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # Leaderboard & Contribution metrics
    points = models.IntegerField(default=0, db_index=True)
    
    is_verified = models.BooleanField(default=False)
    
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email
