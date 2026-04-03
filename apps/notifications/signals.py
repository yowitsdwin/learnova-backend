from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.resources.models import Rating, Comment
from .models import Notification

@receiver(post_save, sender=Rating)
def create_rating_notification(sender, instance, created, **kwargs):
    if created:
        recipient = instance.resource.uploaded_by
        # Don't notify if rating your own resource or if recipient is null
        if recipient and instance.user != recipient:
            Notification.objects.create(
                recipient=recipient,
                actor=instance.user,
                verb='rated your resource',
                target_model='Resource',
                target_object_id=instance.resource.id
            )

@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    if created:
        # Check if it's a thread reply
        if instance.parent:
            recipient = instance.parent.user
            verb = 'replied to your comment'
            target_model = 'Comment'
            target_object_id = instance.parent.id
        else:
            recipient = instance.resource.uploaded_by
            verb = 'commented on your resource'
            target_model = 'Resource'
            target_object_id = instance.resource.id
            
        # Prevent notifying oneself or null recipient
        if recipient and instance.user != recipient:
            Notification.objects.create(
                recipient=recipient,
                actor=instance.user,
                verb=verb,
                target_model=target_model,
                target_object_id=target_object_id
            )
