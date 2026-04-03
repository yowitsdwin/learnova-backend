from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import BasePermission
from django.contrib.auth import get_user_model
from django.core.cache import cache
import psutil
from apps.resources.models import Resource
from apps.curriculum.models import Subject

User = get_user_model()

class IsAdminPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.role == 'ADMIN' or request.user.is_staff)
        )

class TeacherOnboardingView(APIView):
    permission_classes = [IsAdminPermission]

    def post(self, request):
        email = request.data.get('email')
        subject_ids = request.data.get('subject_ids', [])
        
        if not email:
            return Response({"error": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        email = email.lower().strip()
        user = User.objects.filter(email=email).first()
        created = False
        
        if not user:
            user = User(email=email, role='TEACHER', is_active=True)
            user.set_unusable_password()
            user.save()
            created = True
        else:
            # Guard: never demote an Admin
            if user.role == 'ADMIN':
                return Response({"error": "Cannot convert an Admin account to Teacher."}, status=status.HTTP_400_BAD_REQUEST)
            if user.role != 'TEACHER':
                user.role = 'TEACHER'
                user.save(update_fields=['role'])
                
        if subject_ids:
            subjects = Subject.objects.filter(id__in=subject_ids)
            user.managed_subjects.set(subjects)
            
        return Response({
            "message": "Teacher boarded successfully",
            "created": created,
            "teacher": {
                "id": str(user.id),
                "email": user.email,
                "subjects": [str(s.id) for s in user.managed_subjects.all()]
            }
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class AdminAnalyticsView(APIView):
    permission_classes = [IsAdminPermission]

    def get(self, request):
        # API Tracking
        total_api_hits = cache.get('admin_api_total_hits', 0)
        gemini_calls = cache.get('admin_api_gemini_calls', 0)
        
        # System Health
        cpu_percent = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Platform Metrics
        total_users = User.objects.count()
        total_teachers = User.objects.filter(role='TEACHER').count()
        total_resources = Resource.objects.count()
        
        return Response({
            "api_usage": {
                "total_requests": total_api_hits,
                "gemini_extractions": gemini_calls
            },
            "system_health": {
                "cpu_utilization": cpu_percent,
                "memory_utilization": memory_percent
            },
            "platform_metrics": {
                "total_users": total_users,
                "total_teachers": total_teachers,
                "total_resources_uploaded": total_resources
            }
        }, status=status.HTTP_200_OK)
