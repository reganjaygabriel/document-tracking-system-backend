"""
Custom middleware for handling CORS and file serving
"""

class CORSMiddleware:
    """
    Middleware to add CORS headers to all responses
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Add CORS headers for media files
        if request.path.startswith('/media/'):
            response['Access-Control-Allow-Origin'] = '*'
            response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
            response['Access-Control-Allow-Headers'] = '*'
            response['Cross-Origin-Resource-Policy'] = 'cross-origin'
            response['Cross-Origin-Embedder-Policy'] = 'unsafe-none'
            
            # Remove X-Frame-Options to allow iframe embedding
            if 'X-Frame-Options' in response:
                del response['X-Frame-Options']
        
        return response
