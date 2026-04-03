from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'role', 'is_verified')
        read_only_fields = ('id', 'email', 'role', 'is_verified')

class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    role = serializers.CharField(required=False, default='STUDENT')
    
    class Meta:
        model = User
        fields = ('email', 'password', 'first_name', 'last_name', 'role')
        
    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        
        # Domain enforcement
        domain = getattr(settings, 'UNIVERSITY_EMAIL_DOMAIN', None)
        if domain and not value.endswith(f'@{domain}'):
            raise serializers.ValidationError(f"Only email addresses from {domain} are allowed.")
            
        return value

    def validate_role(self, value):
        forbidden_roles = ['ADMIN', 'TEACHER', 'MODERATOR']
        if value.upper() in forbidden_roles:
            raise serializers.ValidationError(f"Registration for role '{value}' is not allowed.")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=validated_data.get('role', 'STUDENT')
        )
        return user

class LeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'role', 'points')
        read_only_fields = fields
