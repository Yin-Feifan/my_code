def _parse_pairs(section, label):
    entries = [entry.strip() for entry in section.split(',')]
    if any(not entry for entry in entries):
        raise ValueError('empty %s list' % label)
    pairs = {}
    for entry in entries:
        if '=' not in entry:
            raise ValueError('%s entry without "=" : %s' % (label, entry))
        name, value = entry.split('=', 1)
        name = name.strip()
        value = value.strip()
        if not name or not value:
            raise ValueError('%s name and value must be non-empty' % label)
        if name in pairs:
            raise ValueError('duplicate %s name: %s' % (label, name))
        pairs[name] = value
    return pairs


def build_lock(spec):
    """TASK-2A: teaching lock spec:str -> dict with
    os_arch, python_tag, abi_tag, libs, env.

    Format:
    os_arch|python_tag|abi_tag;lib=version,lib=version;KEY=value,KEY=value
    Example:
    linux_x86_64|cp39|cp39;libc.so.6=2.31,libvision.so.1=1.4.0;MODEL_HOME=/opt/models

    Strip surrounding whitespace of the whole spec and of each field.
    There must be exactly three semicolon-separated sections.
    Section 1 must have exactly three non-empty pipe fields.
    Sections 2 and 3 must each contain at least one name=value pair.
    Split each pair on the first '='. Names and values must be non-empty
    after strip. Duplicate library names or environment keys raise ValueError.
    Empty environment values are not usable and must raise ValueError.
    Reject malformed specs with ValueError. No filesystem or network I/O.
    """
    text = spec.strip()
    if not text:
        raise ValueError('lock spec is empty')
    sections = [section.strip() for section in text.split(';')]
    if len(sections) != 3:
        raise ValueError('lock spec must have exactly 3 sections')
    tags = [tag.strip() for tag in sections[0].split('|')]
    if len(tags) != 3 or any(not tag for tag in tags):
        raise ValueError('first section must have 3 non-empty fields')
    return {
        'os_arch': tags[0],
        'python_tag': tags[1],
        'abi_tag': tags[2],
        'libs': _parse_pairs(sections[1], 'library'),
        'env': _parse_pairs(sections[2], 'environment'),
    }


def classify_reproduction(lock, candidate):
    """TASK-2B: lock:dict, candidate:dict -> one of
    'lock-mismatch' | 'host-drift' | 'isolation-missing' | 'reproduced'.

    Check in this exact order:
    1) If candidate os_arch or python_tag or abi_tag != lock counterparts,
       or set(lock libs names) != set(candidate libs names),
       or set(lock env keys) != set(candidate env keys)
       -> 'lock-mismatch'
    2) Else if any library version differs, or any environment value differs,
       or either side has an empty-string environment value
       -> 'host-drift'
    3) Else if candidate isolation != 'isolated'
       or leaked_host_paths is a non-empty list
       -> 'isolation-missing'
    4) Else 'reproduced'

    Teaching classifier, not a real container runtime or loader.
    Pure function, no I/O. Use exact string comparison.
    """
    if (candidate.get('os_arch') != lock.get('os_arch')
            or candidate.get('python_tag') != lock.get('python_tag')
            or candidate.get('abi_tag') != lock.get('abi_tag')):
        return 'lock-mismatch'

    lock_libs = lock.get('libs') or {}
    cand_libs = candidate.get('libs') or {}
    if set(lock_libs) != set(cand_libs):
        return 'lock-mismatch'

    lock_env = lock.get('env') or {}
    cand_env = candidate.get('env') or {}
    if set(lock_env) != set(cand_env):
        return 'lock-mismatch'

    for name, version in lock_libs.items():
        if cand_libs.get(name) != version:
            return 'host-drift'
    for key, value in lock_env.items():
        if cand_env.get(key) != value:
            return 'host-drift'
    if '' in lock_env.values() or '' in cand_env.values():
        return 'host-drift'

    if candidate.get('isolation') != 'isolated':
        return 'isolation-missing'
    if candidate.get('leaked_host_paths'):
        return 'isolation-missing'

    return 'reproduced'
