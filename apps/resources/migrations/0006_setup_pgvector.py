from django.db import migrations
from pgvector.django import VectorExtension

class Migration(migrations.Migration):

    dependencies = [
        ('resources', '0005_resource_is_flagged_resource_moderation_reason_and_more'),
    ]

    operations = [
        VectorExtension(),
    ]
