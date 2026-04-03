import logging
from celery import shared_task
from django.contrib.auth import get_user_model
from django.db.models import Sum, Q, IntegerField, Case, When, F, Value
from django.apps import apps

logger = logging.getLogger(__name__)

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    autoretry_for=(Exception,),
)
def sync_user_points(self, user_id):
    """
    Recalculates a specific user's total points based on their uploads and ratings.
    This logic is moved to Celery to perform aggregation without blocking the 
    request cycle or causing potential database row-locks during high frequency rating.
    """
    User = get_user_model()
    Rating = apps.get_model('resources', 'Rating')
    
    try:
        user = User.objects.get(id=user_id)
        
        # 1. Base points for uploaded active resources (+10 each)
        upload_points = user.uploaded_resources.filter(is_active=True).count() * 10
        
        # 2. Rating points based on the community's votes on their resources
        # Rating values: 5 stars -> +5, 4 stars -> +2, 3 stars -> 0, 2 stars -> -2, 1 star -> -5
        rating_points = Rating.objects.filter(resource__uploaded_by=user).aggregate(
            total=Sum(
                Case(
                    When(score=5, then=Value(5)),
                    When(score=4, then=Value(2)),
                    When(score=3, then=Value(0)),
                    When(score=2, then=Value(-2)),
                    When(score=1, then=Value(-5)),
                    default=Value(0),
                    output_field=IntegerField()
                )
            )
        )['total'] or 0
        
        final_points = upload_points + rating_points
        
        if user.points != final_points:
            user.points = final_points
            user.save(update_fields=['points'])
            
        return f"Synchronized points for {user.email}: {final_points}"
        
    except User.DoesNotExist:
        return f"User {user_id} not found."
    except Exception as e:
        logger.error(f"Failed to sync points for user {user_id}: {str(e)}")
        raise
