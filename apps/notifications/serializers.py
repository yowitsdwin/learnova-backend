from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.get_full_name', read_only=True)
    actor_email = serializers.EmailField(source='actor.email', read_only=True)
    
    class Meta:
        model = Notification
        fields = (
            'id', 'actor_name', 'actor_email', 'verb', 
            'target_model', 'target_object_id', 
            'is_read', 'created_at'
        )
        read_only_fields = fields
