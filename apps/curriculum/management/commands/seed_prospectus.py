import json
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.curriculum.models import Program, Subject, ProgramSubject

class Command(BaseCommand):
    help = 'Seeds the database with Master Prospectus data from a JSON file'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Path to the JSON seed file')

    def handle(self, *args, **kwargs):
        json_file = kwargs['json_file']

        try:
            with open(json_file, 'r') as file:
                data = json.load(file)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'File "{json_file}" does not exist.'))
            return
        except json.JSONDecodeError:
            self.stdout.write(self.style.ERROR(f'File "{json_file}" is not a valid JSON file.'))
            return

        try:
            with transaction.atomic():
                self.stdout.write(self.style.NOTICE('Starting Prospectus Seeding...'))
                
                # Seed Programs
                programs_data = data.get('programs', [])
                for p_data in programs_data:
                    program, created = Program.objects.get_or_create(
                        code=p_data['code'],
                        defaults={'name': p_data.get('name', ''), 'description': p_data.get('description', '')}
                    )
                    if created:
                        self.stdout.write(self.style.SUCCESS(f'Created Program: {program.code}'))

                # Seed Subjects
                subjects_data = data.get('subjects', [])
                subject_instances = {}
                for s_data in subjects_data:
                    subject, created = Subject.objects.get_or_create(
                        code=s_data['code'],
                        defaults={
                            'title': s_data.get('title', ''),
                            'description': s_data.get('description', ''),
                            'year_level': s_data.get('year_level'),
                            'semester': s_data.get('semester')
                        }
                    )
                    subject_instances[subject.code] = subject
                    if created:
                        self.stdout.write(self.style.SUCCESS(f'Created Subject: {subject.code}'))

                # Map Relationships
                mappings = data.get('mappings', [])
                for m in mappings:
                    prog_code = m['program']
                    subj_code = m['subject']
                    is_core = m.get('is_core', True)

                    program = Program.objects.filter(code=prog_code).first()
                    subject = subject_instances.get(subj_code) or Subject.objects.filter(code=subj_code).first()

                    if program and subject:
                        ps, created = ProgramSubject.objects.get_or_create(
                            program=program,
                            subject=subject,
                            defaults={'is_core': is_core}
                        )
                        if created:
                            self.stdout.write(self.style.SUCCESS(f'Mapped {subject.code} to {program.code}'))
                    else:
                        missing = []
                        if not program: missing.append(f"Program '{prog_code}'")
                        if not subject: missing.append(f"Subject '{subj_code}'")
                        self.stdout.write(self.style.WARNING(f"Skipping mapping {prog_code}-{subj_code}. Missing: {', '.join(missing)}"))

                self.stdout.write(self.style.SUCCESS('Successfully seeded the Master Prospectus!'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'An error occurred during seeding: {str(e)}'))
            # Transaction is rolled back automatically
