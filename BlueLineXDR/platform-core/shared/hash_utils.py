import hashlib

def calculate_sha256(filepath: str) -> str:
    """Calculate SHA-256 for physical files ensuring evidence integrity."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_hash(filepath: str, expected_hash: str) -> bool:
    """Verify that file content has not been tampered with."""
    return calculate_sha256(filepath).lower() == expected_hash.lower()
