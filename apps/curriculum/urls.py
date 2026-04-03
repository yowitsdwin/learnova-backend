from django.urls import path
from .views import ProgramListView, SubjectListView, ProgramSubjectListView
from apps.resources.views import SubjectResourceListView

app_name = 'curriculum'

urlpatterns = [
    path('programs/', ProgramListView.as_view(), name='program-list'),
    path('subjects/', SubjectListView.as_view(), name='subject-list'),
    path('subjects/<uuid:subject_id>/resources/', SubjectResourceListView.as_view(), name='subject-resources'),
    path('programs/<uuid:id>/subjects/', ProgramSubjectListView.as_view(), name='program-subjects'),
]
