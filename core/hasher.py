import hashlib
import bcrypt

class Hasher:
    def __init__(self, hash_type: str):
        self.hash_type = hash_type.lower()
        
    def check_password(self, password: str, target_hash: str) -> bool:
        if self.hash_type == "md5":
            return hashlib.md5(password.encode('utf-8')).hexdigest() == target_hash
        elif self.hash_type == "sha1":
            return hashlib.sha1(password.encode('utf-8')).hexdigest() == target_hash
        elif self.hash_type == "sha256":
            return hashlib.sha256(password.encode('utf-8')).hexdigest() == target_hash
        elif self.hash_type == "bcrypt":
            try:
                return bcrypt.checkpw(password.encode('utf-8'), target_hash.encode('utf-8'))
            except ValueError:
                return False
        else:
            raise ValueError(f"Unsupported hash type: {self.hash_type}")
