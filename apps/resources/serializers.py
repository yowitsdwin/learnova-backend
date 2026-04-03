from rest_framework import serializers
from .models import Resource, Rating, Comment
from apps.users.serializers import UserSerializer
from apps.curriculum.serializers import SubjectSerializer
from apps.curriculum.models import Subject

class ResourceSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    subject_details = SubjectSerializer(source='subject', read_only=True)
    verified_teachers = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Resource
        fields = (
            'id', 'title', 'description', 'file',
            'subject', 'subject_details', 'uploaded_by',
            'file_size', 'file_type', 'is_active',
            'average_rating', 'total_ratings',
            'created_at', 'updated_at', 'extraction_status',
            'summary', 'tags', 'is_flagged', 'moderation_status', 'moderation_reason',
            'is_official', 'verified_teachers', 'verification_date'
        )
        read_only_fields = (
            'id', 'file_size', 'file_type', 'is_active', 'average_rating', 'total_ratings',
            'created_at', 'updated_at', 'extraction_status',
            'summary', 'tags', 'is_flagged', 'moderation_status', 'moderation_reason',
            'is_official', 'verified_teachers', 'verification_date'
        )

class ResourceUploadSerializer(serializers.ModelSerializer):
    """
    Simpler serializer specifically for taking POST requests and associating the logged-in user
    """
    class Meta:
        model = Resource
        fields = ('id', 'title', 'description', 'file', 'subject')
        read_only_fields = ('id',)

    def create(self, validated_data):
        from django.db import transaction, connection
        import hashlib

        # We manually attach the user in the View
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['uploaded_by'] = request.user

        uploaded_file = validated_data.get('file')
        file_hash = ""

        if uploaded_file:
            sha256_hash = hashlib.sha256()
            for chunk in uploaded_file.chunks():
                sha256_hash.update(chunk)
            file_hash = sha256_hash.hexdigest()
            uploaded_file.seek(0)

        with transaction.atomic():
            if file_hash:
                # Prevent race conditions with an explicit Postgres advisory transaction lock
                lock_id = int(file_hash[:15], 16)
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(%s)", [lock_id])

                existing = Resource.objects.filter(file_hash=file_hash).first()
                if existing:
                    # Prevent S3 re-upload, use the existing DB filename directly
                    validated_data['file'] = existing.file.name
                    validated_data['file_size'] = existing.file_size
                    validated_data['file_type'] = existing.file_type
                    validated_data['extracted_text'] = existing.extracted_text
                    validated_data['extraction_status'] = existing.extraction_status
                    
            validated_data['file_hash'] = file_hash
            resource = super().create(validated_data)
            
            # Only enqueue extraction if it hasn't been completed yet (e.g. for new uploads or re-uploads that failed)
            if resource.extraction_status != 'COMPLETED':
                from apps.ai_processor.tasks import process_resource_text
                # Enqueue the Celery extraction task after the database transaction is fully committed
                transaction.on_commit(lambda: process_resource_text.delay(resource.id))
            
            return resource

class RatingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Rating
        fields = ('id', 'user', 'score', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

    def validate_score(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Score must be between 1 and 5.")
        return value

class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ('id', 'user', 'parent', 'text', 'replies', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'replies', 'created_at', 'updated_at')

    def get_replies(self, obj):
        replies = obj.replies.select_related('user').filter(is_active=True)
        if replies.exists():
            return CommentSerializer(replies, many=True, context=self.context).data
        return []
