from django.contrib import admin
from django.urls import path, include
from core.health.views import health_check

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health_check'),
    path('api/auth/', include('apps.users.urls')),
    path('api/curriculum/', include('apps.curriculum.urls')),
    path('api/resources/', include('apps.resources.urls')),
    path('api/moderation/', include('apps.moderation.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
