from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from apps.resources.models import Resource
from .models import ModerationAction
from .serializers import FlaggedResourceSerializer

class IsModerator(permissions.BasePermission):
    """
    Allows access only to users with the MODERATOR or ADMIN role.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in ['MODERATOR', 'ADMIN'])

class ModerationQueueListView(generics.ListAPIView):
    """
    Retrieves all newly flagged Resources awaiting manual review.
    """
    permission_classes = [IsModerator]
    serializer_class = FlaggedResourceSerializer
    
    def get_queryset(self):
        return Resource.objects.filter(is_flagged=True, moderation_status='PENDING').order_by('-created_at')

class ModerationActionView(APIView):
    """
    Allows a Moderator to Accept or Reject AI flagged documents.
    """
    permission_classes = [IsModerator]
    
    def post(self, request, resource_id):
        action = request.data.get('action') # 'APPROVE' or 'REJECT'
        reason = request.data.get('reason', '') # Optional reasoning
        resource = get_object_or_404(Resource, id=resource_id)
        
        if resource.moderation_status != 'PENDING':
            return Response({"error": "Resource is not pending moderation."}, status=status.HTTP_400_BAD_REQUEST)
            
        if action == 'APPROVE':
            resource.moderation_status = 'APPROVED'
            resource.is_active = True
        elif action == 'REJECT':
            resource.moderation_status = 'REJECTED'
            resource.is_active = False # Mask file immediately from clients
        else:
            return Response({"error": "Invalid action. Choose APPROVE or REJECT."}, status=status.HTTP_400_BAD_REQUEST)
            
        resource.save(update_fields=['moderation_status', 'is_active'])
        
        # Log the audit trail action immutable bound to the requesting moderator
        ModerationAction.objects.create(
            resource=resource,
            moderator=request.user,
            action=resource.moderation_status,
            reason=reason
        )
        
        return Response({
            "message": f"Resource {action.lower()}d successfully.",
            "resource_id": resource.id,
            "status": resource.moderation_status
        }, status=status.HTTP_200_OK)
