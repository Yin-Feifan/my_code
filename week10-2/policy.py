import re


def range_headers(offset):
    """TASK-2A: offset:int >=0 in bytes -> dict[str,str].
    Always identity. At zero omit Range; otherwise bytes=n-.
    Negative offset raises ValueError. See 学生任务书.
    """
    if offset < 0:
        raise ValueError('offset must be non-negative')
    headers = {'Accept-Encoding': 'identity'}
    if offset > 0:
        headers['Range'] = 'bytes=%d-' % offset
    return headers


def write_mode(status, headers, offset):
    """TASK-2B: status:int, standard-case headers:dict, offset:int -> wb/ab.
    Malformed/unsafe/negative -> ValueError. Single suffix range only.
    Legal 206 at offset=0 -> wb; at positive offset -> ab.
    All range checks are specified in 学生任务书.
    """
    if offset < 0:
        raise ValueError('offset must be non-negative')
    if status == 200:
        return 'wb'
    if status != 206:
        raise ValueError('unexpected status: %s' % status)

    lookup = {key.lower(): value for key, value in headers.items()}
    content_range = lookup.get('content-range')
    if content_range is None:
        raise ValueError('206 without Content-Range')
    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', content_range.strip())
    if not match:
        raise ValueError('malformed Content-Range: %s' % content_range)

    first = int(match.group(1))
    last = int(match.group(2))
    total = int(match.group(3))
    if first != offset:
        raise ValueError('range start mismatch')
    if not 0 <= first <= last < total:
        raise ValueError('invalid range bounds')
    if last != total - 1:
        raise ValueError('range does not end at total-1')

    length = lookup.get('content-length')
    if length is None:
        raise ValueError('missing Content-Length')
    if int(length) != last - first + 1:
        raise ValueError('Content-Length mismatch')

    return 'ab' if offset > 0 else 'wb'
