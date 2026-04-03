from django.db import models, transaction
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import Resource
import uuid

class Rating(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ratings')
    score = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'resources'
        # Enforce exactly ONE rating per user per resource
        constraints = [
            models.UniqueConstraint(fields=['resource', 'user'], name='unique_resource_rating')
        ]
        
    def __str__(self):
        return f"{self.user.email} rated {self.resource.title} - {self.score} stars"


class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    
    # Self-referencing constraint natively establishing hierarchical discussions
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    text = models.TextField()
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'resources'
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.user.email} on {self.resource.title}"

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Avg, Count

@receiver(post_save, sender=Rating)
@receiver(post_delete, sender=Rating)
@transaction.atomic
def update_resource_rating_metrics(sender, instance, **kwargs):
    """
    Recalculates the average_rating and total_ratings for a Resource 
    whenever a Rating is created, updated, or deleted.
    """
    # Secure row-level lock for the resource to prevent race conditions during recalculation
    resource = Resource.objects.select_for_update().get(id=instance.resource_id)
    
    # Aggregate metrics utilizing database-level speed 
    aggs = resource.ratings.aggregate(
        avg_score=Avg('score'),
        count=Count('id')
    )
    
    resource.average_rating = aggs['avg_score'] or 0.0
    resource.total_ratings = aggs['count'] or 0
    # Use update_fields to narrowly commit without triggering full model saving loops
    resource.save(update_fields=['average_rating', 'total_ratings'])


# Reputation Point Allocation System (Asynchronous)

def _trigger_point_update(user):
    """
    Triggers an asynchronous point synchronization task in Celery.
    Move the main aggregation complexity away from the request/response cycle.
    """
    if user and user.is_authenticated:
        from apps.users.tasks import sync_user_points
        sync_user_points.delay(str(user.id))

@receiver(post_save, sender=Resource)
@receiver(post_delete, sender=Resource)
def update_points_on_upload(sender, instance, **kwargs):
    """ Re-evaluate points when a Resource is created or deleted """
    if instance.uploaded_by:
        _trigger_point_update(instance.uploaded_by)

# Hook into the existing Rating signals to additionally scale uploader points
@receiver(post_save, sender=Rating)
@receiver(post_delete, sender=Rating)
def update_points_on_rating(sender, instance, **kwargs):
    """ Re-evaluate points for the uploader when their resource receives community ratings """
    if instance.resource and instance.resource.uploaded_by:
        _trigger_point_update(instance.resource.uploaded_by)
