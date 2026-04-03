from rest_framework import generics, status, serializers
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from .serializers import RegistrationSerializer, UserSerializer, LeaderboardSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add user data to the response payload
        user_serializer = UserSerializer(self.user)
        data['user'] = user_serializer.data
        
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate JWT tokens upon registration
        refresh = RefreshToken.for_user(user)
        # The original code used UserSerializer(user).data, which is more explicit
        # The requested change uses serializer.data, which is from RegistrationSerializer
        # Assuming the intent is to use the data from the registration serializer for the response
        return Response({
            'user': serializer.data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)



class LeaderboardView(generics.ListAPIView):
    """
    Returns the top contributors on LearNova ordered descending by points.
    """
    serializer_class = LeaderboardSerializer
    # Allow authenticated users to view the leaderboard natively
    permission_classes = [IsAuthenticated]
    
    @method_decorator(cache_page(60 * 15)) # Cache for 15 minutes
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        return User.objects.filter(is_active=True).order_by('-points')

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Retrieves and updates the currently authenticated user's profile.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # Override to automatically return the user making the request
        return self.request.user
