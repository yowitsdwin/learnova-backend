import uuid
from django.db import models
from django.conf import settings

class Notification(models.Model):
    """
    Tracks application-wide alerts when Users interact with User-uploaded content.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # The user receiving the notification natively (e.g. Uploader)
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications', db_index=True)
    
    # The user triggering the interaction structurally (e.g. Rater, Commenter)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications_triggered')
    
    verb = models.CharField(max_length=50, help_text="e.g. 'rated', 'commented on', 'replied to'")
    
    # Identify the targeted object loosely decoupling nested keys
    target_model = models.CharField(max_length=50, help_text="e.g 'Resource', 'Comment'")
    target_object_id = models.UUIDField(help_text="The actual ID of the object targeted")
    
    is_read = models.BooleanField(default=False, db_index=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return f"{self.actor} {self.verb} {self.target_model} for {self.recipient}"
