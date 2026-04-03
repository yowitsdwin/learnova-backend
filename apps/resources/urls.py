from django.urls import path
from .views import (
    ResourceUploadView,
    SubjectResourceListView,
    ResourceSearchView,
    ResourceBrowseView,
    ResourceDetailView,
    RateResourceView,
    CommentResourceView,
    UserUploadsView,
    UserUploadsView,
    ResourceVerifyView,
    ResourceDownloadView
)

app_name = 'resources'

urlpatterns = [
    path('upload/', ResourceUploadView.as_view(), name='resource-upload'),
    path('search/', ResourceSearchView.as_view(), name='resource-search'),
    path('browse/', ResourceBrowseView.as_view(), name='resource-browse'),
    path('<uuid:pk>/', ResourceDetailView.as_view(), name='resource-detail'),
    path('<uuid:pk>/rate/', RateResourceView.as_view(), name='resource-rate'),
    path('<uuid:pk>/comments/', CommentResourceView.as_view(), name='resource-comments'),
    path('<uuid:pk>/verify/', ResourceVerifyView.as_view(), name='resource-verify'),
    path('<uuid:pk>/download/', ResourceDownloadView.as_view(), name='resource-download'),
    path('subject/<uuid:subject_id>/', SubjectResourceListView.as_view(), name='subject-resources'),
    path('me/uploads/', UserUploadsView.as_view(), name='user-uploads'),
]
