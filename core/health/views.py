from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings

@api_view(['GET'])
def health_check(request):
    env = "dev" if settings.DEBUG else "prod"
    return Response({
        "status": "ok",
        "service": "LearNova",
        "environment": env
    })
