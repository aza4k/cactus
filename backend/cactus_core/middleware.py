from django.middleware.gzip import GZipMiddleware


class ApiGZipMiddleware(GZipMiddleware):
    """Gzips JSON responses (5-10x smaller on slow mobile links), but never live streams:
    compressing them would hold chunks back until the buffer fills."""

    def process_response(self, request, response):
        if response.get("Content-Type", "").startswith(("application/x-ndjson", "text/event-stream")):
            return response
        return super().process_response(request, response)
