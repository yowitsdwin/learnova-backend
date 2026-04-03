from rest_framework import serializers
from apps.resources.models import Resource

class FlaggedResourceSerializer(serializers.ModelSerializer):
    """
    Serializer for the administration moderation queue, pulling objects flagged by the AI engine.
    """
    uploaded_by_email = serializers.EmailField(source='uploaded_by.email', read_only=True)
    author_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    
    class Meta:
        model = Resource
        fields = (
            'id', 'title', 'description', 'file', 'file_type', 
            'uploaded_by_email', 'author_name', 'created_at',
            'is_flagged', 'moderation_status', 'moderation_reason',
            'summary', 'tags'
        )
        read_only_fields = fields
