import os
import django
from celery.result import AsyncResult
import time

# Setup django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.base')
django.setup()

from apps.ai_processor.tasks import test_background_task

print("Dispatching Celery Background Task...")
result = test_background_task.delay(5)

print(f"Task ID: {result.id}")
print("Waiting for completion...")

# Poll the result
while not result.ready():
    print(f"Status: {result.status}...")
    time.sleep(1)

print(f"\nFinal Status: {result.status}")
print(f"Result: {result.result}")
