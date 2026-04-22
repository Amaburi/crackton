def detect_hash_type(target_hash: str) -> str:
    target_hash = target_hash.strip()
    if target_hash.startswith("$2b$") or target_hash.startswith("$2a$") or target_hash.startswith("$2y$"):
        return "bcrypt"
    
    length = len(target_hash)
    if length == 32:
        return "md5"
    elif length == 40:
        return "sha1"
    elif length == 64:
        return "sha256"
    else:
        return "unknown"
