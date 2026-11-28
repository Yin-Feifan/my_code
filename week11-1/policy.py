def parse_runtime(spec):
    """TASK-1A: teaching runtime spec:str -> (os_arch:str, python_tag:str, abi_tag:str).

    Format 'os_arch|python_tag|abi_tag', e.g. 'linux_x86_64|cp39|cp39'.
    Strip surrounding whitespace; also strip each field.
    Reject empty or malformed specs (wrong number of fields, empty field)
    with ValueError. No filesystem or network I/O.
    """
    text = spec.strip()
    if not text:
        raise ValueError('runtime spec is empty')
    parts = text.split('|')
    if len(parts) != 3:
        raise ValueError('runtime spec must have exactly 3 fields')
    fields = [part.strip() for part in parts]
    if any(not field for field in fields):
        raise ValueError('runtime spec has an empty field')
    return fields[0], fields[1], fields[2]


def classify_compatibility(artifact, host):
    """TASK-1B: artifact:dict, host:dict -> one of
    'compatible' | 'abi-mismatch' | 'missing-library' | 'env-missing'.

    Check in this exact order:
    1) If artifact os_arch or python_tag or abi_tag != host counterparts
       -> 'abi-mismatch'
    2) Else if any name in artifact['libs'] is absent from host['libs']
       -> 'missing-library'
    3) Else if any key in artifact['env'] is missing from host['env']
       or has an empty string value there -> 'env-missing'
    4) Else 'compatible'

    Teaching classifier, not a complete security/loader model.
    Pure function, no I/O.
    """
    if (artifact.get('os_arch') != host.get('os_arch')
            or artifact.get('python_tag') != host.get('python_tag')
            or artifact.get('abi_tag') != host.get('abi_tag')):
        return 'abi-mismatch'

    host_libs = host.get('libs') or []
    for name in artifact.get('libs') or []:
        if name not in host_libs:
            return 'missing-library'

    host_env = host.get('env') or {}
    for key in artifact.get('env') or {}:
        if key not in host_env or host_env[key] == '':
            return 'env-missing'

    return 'compatible'
