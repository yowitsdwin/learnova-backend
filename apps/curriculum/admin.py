from django.contrib import admin
from .models import Program, Subject, ProgramSubject

from django.db.models import Count

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active', 'get_subject_count', 'created_at')
    search_fields = ('code', 'name')
    list_filter = ('is_active',)
    list_per_page = 20

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(subject_count=Count('program_subjects'))
        return qs

    def get_subject_count(self, obj):
        return obj.subject_count
    
    get_subject_count.short_description = 'Subjects Enrolled'
    get_subject_count.admin_order_field = 'subject_count'

class ProgramSubjectInline(admin.TabularInline):
    model = ProgramSubject
    extra = 1

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'year_level', 'semester', 'is_active')
    search_fields = ('code', 'title')
    list_filter = ('year_level', 'semester', 'is_active')
    inlines = [ProgramSubjectInline]
    list_per_page = 20

@admin.register(ProgramSubject)
class ProgramSubjectAdmin(admin.ModelAdmin):
    list_display = ('program', 'subject', 'is_core', 'created_at')
    list_filter = ('program', 'is_core', 'subject__year_level', 'subject__semester')
    search_fields = ('program__code', 'program__name', 'subject__code', 'subject__title')
    list_per_page = 20
