from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin
import time

class AdminAnalyticsMiddleware(MiddlewareMixin):
    """
    Tracks API usage metrics globally in Redis cache.
    """
    def process_request(self, request):
        request.start_time = time.time()
        
    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            # Basic total API hit counter
            if request.path.startswith('/api/'):
                cache_key = 'admin_api_total_hits'
                try:
                    cache.incr(cache_key)
                except ValueError:
                    cache.set(cache_key, 1, timeout=None)
                    
            # Basic Gemini tracking
            # If the endpoint is something that usually calls Gemini we can track it.
            if '/api/resources/upload/' in request.path and response.status_code == 201:
                gemini_key = 'admin_api_gemini_calls'
                try:
                    cache.incr(gemini_key)
                except ValueError:
                    cache.set(gemini_key, 1, timeout=None)
        
        return response
