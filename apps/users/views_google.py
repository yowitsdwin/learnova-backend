from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
import logging

from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

User = get_user_model()
logger = logging.getLogger(__name__)

class GoogleOAuthView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        code = request.data.get('code')
        if not code:
            return Response({'error': 'Authorization code is missing.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            client_config = {
                "web": {
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            }

            flow = Flow.from_client_config(
                client_config,
                scopes=[
                    'openid', 
                    'https://www.googleapis.com/auth/userinfo.email', 
                    'https://www.googleapis.com/auth/userinfo.profile'
                ],
            )
            flow.redirect_uri = settings.GOOGLE_REDIRECT_URI

            flow.fetch_token(code=code)
            credentials = flow.credentials

            id_info = id_token.verify_oauth2_token(
                credentials.id_token,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )

            email = id_info.get('email', '').lower()
            first_name = id_info.get('given_name', '')
            last_name = id_info.get('family_name', '')

            if not email:
                return Response({'error': 'Google authentication failed to provide an email.'}, status=status.HTTP_400_BAD_REQUEST)

            # Retrieve or construct user structure ignoring domain rule
            created_flag = False
            user = User.objects.filter(email=email).first()

            if not user:
                # Need to manually create and bypass the manager validation if custom manager 
                # validation exists. The instructions mention the domain restriction stays on manual form
                # Create standard user dict and bypass
                user = User(
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    role='STUDENT',
                    is_active=True,
                )
                user.set_unusable_password()
                user.save()
                created_flag = True
            else:
                # If user exists (e.g. pre-initialized by Admin as TEACHER)
                # Ensure we sync their first and last name if missing payload
                updated = False
                if not user.first_name and first_name:
                    user.first_name = first_name
                    updated = True
                if not user.last_name and last_name:
                    user.last_name = last_name
                    updated = True
                if updated:
                    user.save(update_fields=['first_name', 'last_name'])

            refresh = RefreshToken.for_user(user)

            return Response({
                'created': created_flag,
                'user': {
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role
                },
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f'Google OAuth Error: {str(e)}')
            return Response({'error': 'Invalid authorization code or failed verification.'}, status=status.HTTP_400_BAD_REQUEST)
