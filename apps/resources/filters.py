import django_filters
from apps.resources.models import Resource

class ResourceFilter(django_filters.FilterSet):
    """
    Structured API Query Parameters filtering resources mapped onto 
    parent subjects dynamically.
    """
    program = django_filters.CharFilter(field_name='subject__program', lookup_expr='icontains')
    year_level = django_filters.NumberFilter(field_name='subject__year_level', lookup_expr='exact')
    semester = django_filters.NumberFilter(field_name='subject__semester', lookup_expr='exact')
    
    # Optional sorting capability mapped locally via django-filter if OrderingFilter isn't active
    ordering = django_filters.OrderingFilter(
        fields=(
            ('created_at', 'created_at'),
            ('title', 'title'),
            ('subject__program', 'program'),
        ),
    )

    class Meta:
        model = Resource
        fields = ['program', 'year_level', 'semester']
