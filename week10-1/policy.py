from urllib.parse import urlsplit


def parse_target(url):
    """TASK-1A: http URL:str -> (host:str, port:int, request_target:str).
    Default port=80, path=/; keep query; omit fragment. Reject non-http
    scheme or missing hostname with ValueError. No network I/O here.
    """
    parts = urlsplit(url.strip())
    if parts.scheme.lower() != 'http':
        raise ValueError('only http is supported')
    host = parts.hostname
    if not host:
        raise ValueError('missing hostname')
    port = parts.port or 80
    target = parts.path or '/'
    if parts.query:
        target = target + '?' + parts.query
    return host, port, target


def classify_response(status, headers):
    """TASK-1B: int, dict[str,str] -> full/partial/error.
    200 full; 206 + Content-Range partial; all other cases error.
    This is a teaching classifier, not complete integrity validation.
    """
    if status == 200:
        return 'full'
    if status == 206 and any(key.lower() == 'content-range' for key in headers):
        return 'partial'
    return 'error'
