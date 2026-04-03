from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, CustomTokenObtainPairView, LeaderboardView, UserProfileView
from .views_google import GoogleOAuthView
from .views_admin import TeacherOnboardingView, AdminAnalyticsView

app_name = 'users'

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('google/', GoogleOAuthView.as_view(), name='google_auth'),
    path('me/', UserProfileView.as_view(), name='user-profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('leaderboard/', LeaderboardView.as_view(), name='user-leaderboard'),
    path('teachers/', TeacherOnboardingView.as_view(), name='teacher-onboarding'),
    path('admin/analytics/', AdminAnalyticsView.as_view(), name='admin-analytics'),
]
