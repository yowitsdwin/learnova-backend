import uuid
from django.db import models
from django.conf import settings
from apps.resources.models import Resource

class ModerationAction(models.Model):
    """
    Audit log tracking moderator actions against flagged resources.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='moderation_logs')
    moderator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='moderated_actions')
    
    action = models.CharField(max_length=20, choices=Resource.MODERATION_STATUS_CHOICES)
    reason = models.TextField(blank=True, help_text="Optional reasoning behind the approval or rejection.")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return f"{self.action} by {self.moderator} on {self.resource.title}"
