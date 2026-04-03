from rest_framework import generics, permissions
from rest_framework.response import Response
from .models import Program, Subject
from .serializers import ProgramSerializer, SubjectSerializer, ProgramDetailSerializer
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

class ProgramListView(generics.ListAPIView):
    """
    Returns a list of all active programs.
    """
    queryset = Program.objects.filter(is_active=True)
    serializer_class = ProgramSerializer
    permission_classes = [permissions.IsAuthenticated]

    @method_decorator(cache_page(60 * 60 * 24))
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

class SubjectListView(generics.ListAPIView):
    """
    Returns a list of all active subjects.
    """
    queryset = Subject.objects.filter(is_active=True)
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @method_decorator(cache_page(60 * 60 * 24))
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
class ProgramSubjectListView(generics.RetrieveAPIView):
    """
    Returns a specific program and all of its associated subjects.
    Uses select_related and prefetch_related for performance.
    """
    queryset = Program.objects.filter(is_active=True).prefetch_related('program_subjects__subject')
    serializer_class = ProgramDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    @method_decorator(cache_page(60 * 60 * 24))
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
