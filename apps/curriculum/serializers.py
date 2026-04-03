from rest_framework import serializers
from .models import Program, Subject, ProgramSubject

class ProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = Program
        fields = ('id', 'code', 'name', 'description', 'is_active')

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ('id', 'code', 'title', 'description', 'year_level', 'semester', 'is_active')

class ProgramSubjectSerializer(serializers.ModelSerializer):
    program = ProgramSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    
    class Meta:
        model = ProgramSubject
        fields = ('id', 'program', 'subject', 'is_core')

class ProgramDetailSerializer(ProgramSerializer):
    subjects = serializers.SerializerMethodField()

    class Meta(ProgramSerializer.Meta):
        fields = ProgramSerializer.Meta.fields + ('subjects',)

    def get_subjects(self, obj):
        # Use the prefetched program_subjects to avoid N+1 queries
        # The view should provide .prefetch_related('program_subjects__subject')
        program_subjects = obj.program_subjects.all()
        subjects = [ps.subject for ps in program_subjects]
        return SubjectSerializer(subjects, many=True).data
