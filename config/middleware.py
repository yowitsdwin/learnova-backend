import time
from django.db import connection
from django.conf import settings

class QueryPerformanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not settings.DEBUG or not request.path.startswith('/api/'):
            return self.get_response(request)

        start_time = time.time()
        initial_queries = len(connection.queries)
        
        response = self.get_response(request)
        
        final_queries = len(connection.queries)
        queries_run = final_queries - initial_queries
        duration = time.time() - start_time
        
        # ANSI escape codes for colors
        color_code = '\033[92m' if queries_run < 5 else ('\033[93m' if queries_run < 15 else '\033[91m')
        reset_code = '\033[0m'
        print(f"{color_code}[PERF] {request.method} {request.path} -> {queries_run} Queries | {duration:.3f}s{reset_code}")
        
        return response
