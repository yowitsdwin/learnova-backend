from .base import *

# Override core variables
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('DJANGO_ALLOWED_HOSTS', default='api.learnova.example.com').split(',')

# Security hardening
SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=True, cast=bool)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# HSTS settings (recommended for production)
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Ensure raw CORS domain config for production
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='https://learnova.example.com').split(',')

# Trusted origins for CSRF if frontend posts from different domain
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

# S3 Migrated configurations
# We ensure AWS_S3_ENDPOINT_URL is None or fully remote so we don't accidentally hit LocalStack
AWS_S3_ENDPOINT_URL = config('AWS_S3_ENDPOINT_URL', default=None)

if not AWS_S3_ENDPOINT_URL:
    # Safest default is to delete it if it's empty so boto3 defaults to AWS servers natively
    del AWS_S3_ENDPOINT_URL

# Logging for Production (Catch errors)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'WARNING',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': True,
        },
        'apps': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
