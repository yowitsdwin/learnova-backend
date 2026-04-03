from django.urls import path
from .views import ModerationQueueListView, ModerationActionView

app_name = 'moderation'

urlpatterns = [
    path('queue/', ModerationQueueListView.as_view(), name='moderation-queue'),
    path('queue/<uuid:resource_id>/action/', ModerationActionView.as_view(), name='moderation-action'),
]
