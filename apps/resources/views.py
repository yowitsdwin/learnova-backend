from rest_framework import generics, permissions, parsers, status
from rest_framework.response import Response
from .models import Resource
from .serializers import ResourceSerializer, ResourceUploadSerializer
from pgvector.django import CosineDistance
from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .filters import ResourceFilter
from .models import Rating, Comment
from .serializers import RatingSerializer, CommentSerializer
from apps.ai_processor.gemini_client import generate_embedding

class ResourceUploadView(generics.CreateAPIView):
    queryset = Resource.objects.all()
    serializer_class = ResourceUploadSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

class SubjectResourceListView(generics.ListAPIView):
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        subject_id = self.kwargs['subject_id']
        return Resource.objects.filter(subject__id=subject_id, is_active=True).select_related('uploaded_by', 'subject').prefetch_related('verified_teachers')


class ResourceSearchView(generics.ListAPIView):
    """
    Takes a search string, converts it to an embedding via Gemini,
    and returns logically similar resources using vector similarity.
    """
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        query = self.request.query_params.get('query', '')
        # Base filter restricting unpublished resources or ones still extracting
        qs = Resource.objects.filter(
            is_active=True, 
            extraction_status='COMPLETED'
        ).select_related('subject', 'uploaded_by').prefetch_related('verified_teachers')
        
        if not query:
            return qs.none()
            
        try:
            query_embedding = generate_embedding(query)
            # Filter where embedding is not null, annotate similarity distance, order ascending
            return qs.filter(embedding__isnull=False) \
                     .annotate(distance=CosineDistance('embedding', query_embedding)) \
                     .order_by('distance')[:20]
        except Exception as e:
            # If embedding generation fails, return empty to not crash the view
            # In a real-world scenario, you might fall back to full-text search here.
            print(f"Search embedding error: {e}")
            return qs.none()

class ResourceBrowseView(generics.ListAPIView):
    """
    Provides structured browsing over active Resources with 
    filtering, sorting, and pagination.
    """
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ResourceFilter
    # Default ordering fields allowed
    ordering_fields = ['created_at', 'title', 'subject__program', 'subject__year_level', 'subject__semester']
    # Default fallback sorting
    ordering = ['-created_at']

    def get_queryset(self):
        return Resource.objects.filter(is_active=True, extraction_status='COMPLETED') \
                               .select_related('subject', 'uploaded_by').prefetch_related('verified_teachers')

class ResourceDetailView(generics.RetrieveAPIView):
    """
    Retrieves a single Resource's full details by its UUID.
    """
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resource.objects.filter(is_active=True).select_related('subject', 'uploaded_by').prefetch_related('verified_teachers')

class RateResourceView(generics.CreateAPIView):
    """
    Creates or updates the user's rating for a specific Resource.
    """
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        resource = generics.get_object_or_404(Resource, pk=self.kwargs['pk'], is_active=True)
        
        # ABUSE PREVENTION: You cannot cast ratings on your own uploads to boost points
        if resource.uploaded_by == request.user:
            return Response({'error': 'You cannot rate your own resources.'}, status=status.HTTP_403_FORBIDDEN)
            
        score = request.data.get('score')
        
        if score is None:
            return Response({'error': 'Score is required'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            score = int(score)
            if score < 1 or score > 5:
                raise ValueError
        except ValueError:
            return Response({'error': 'Score must be an integer between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)

        # Update or create atomically overriding the constraint safely
        rating, created = Rating.objects.update_or_create(
            resource=resource, user=request.user,
            defaults={'score': score}
        )
        
        # Manually trigger signal by saving to ensure post_save aggregates correctly 
        # (update_or_create internally calls save(), triggering the signal)
        
        serializer = self.get_serializer(rating)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CommentResourceView(generics.ListCreateAPIView):
    """
    Lists top-level comments for a resource (GET) or posts a new comment/reply (POST).
    """
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None # Show all comments for now, nested scaling limits tree sizes

    def get_queryset(self):
        resource = generics.get_object_or_404(Resource, pk=self.kwargs['pk'], is_active=True)
        # Only return top-level comments; replies are nested by the serializer natively
        return Comment.objects.filter(resource=resource, parent__isnull=True, is_active=True)

    def perform_create(self, serializer):
        resource = generics.get_object_or_404(Resource, pk=self.kwargs['pk'], is_active=True)
        # Parent lookup
        parent_id = self.request.data.get('parent')
        parent = None
        if parent_id:
            parent = generics.get_object_or_404(Comment, pk=parent_id, resource=resource)
            
        serializer.save(user=self.request.user, resource=resource, parent=parent)

class UserUploadsView(generics.ListAPIView):
    """
    Returns a list of all active resources uploaded by the requesting user.
    """
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resource.objects.filter(
            uploaded_by=self.request.user, 
            is_active=True
        ).select_related('subject', 'uploaded_by').prefetch_related('verified_teachers').order_by('-created_at')

from django.utils import timezone
from django.db.models import F

class ResourceVerifyView(generics.UpdateAPIView):
    """
    Allows a Teacher to verify a resource, appending their badge and granting points.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        if request.user.role != 'TEACHER':
            return Response({"error": "Only Teachers can verify resources."}, status=status.HTTP_403_FORBIDDEN)
            
        resource = generics.get_object_or_404(Resource, pk=self.kwargs['pk'], is_active=True)
        
        if not request.user.managed_subjects.filter(id=resource.subject.id).exists():
            return Response({"error": "You do not manage the subject assigned to this resource."}, status=status.HTTP_403_FORBIDDEN)

        if resource.verified_teachers.filter(id=request.user.id).exists():
            return Response({"error": "You have already verified this resource."}, status=status.HTTP_400_BAD_REQUEST)
            
        # Add teacher to verified_teachers ManyToMany relationship
        resource.verified_teachers.add(request.user)
        resource.verification_date = timezone.now() # Update global 'last verified' date
        resource.save(update_fields=['verification_date'])
        
        # Award bonus points atomically
        if resource.uploaded_by:
            resource.uploaded_by.points = F('points') + 50
            resource.uploaded_by.save(update_fields=['points'])
            
        return Response({
            "success": True,
            "message": "Resource verified successfully and bonus points awarded."
        }, status=status.HTTP_200_OK)

class ResourceDownloadView(generics.GenericAPIView):
    """
    Generates a secure, short-lived AWS S3 presigned URL for a resource.
    Enforces a 'Soft-Delete' check to ensure deactivated resources remain inaccessible.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        # Fetch resource without filtering is_active in queryset to handle custom error message
        resource = generics.get_object_or_404(Resource, pk=self.kwargs['pk'])
        
        # Soft-Delete / Authorization Check
        if not resource.is_active:
            return Response(
                {"error": "Resource is deactivated and inaccessible."}, 
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            # Under S3Boto3Storage, accessing .url triggers the S3 client to generate a presigned URL
            url = resource.file.url
            return Response({"download_url": url}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": "Failed to generate secure download link."}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
