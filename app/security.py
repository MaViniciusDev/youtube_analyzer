from cryptography.fernet import Fernet
from app.config import settings

def get_fernet():
    key = settings.TOKEN_ENCRYPTION_KEY
    if not key:
        # Fallback or error - for now we raise error as it is required
        raise ValueError("TOKEN_ENCRYPTION_KEY is not set.")
    return Fernet(key)

def encrypt_token(token: str) -> bytes:
    """Encrypts a token string into bytes."""
    f = get_fernet()
    return f.encrypt(token.encode())

def decrypt_token(token_blob: bytes) -> str:
    """Decrypts bytes back into the token string."""
    f = get_fernet()
    return f.decrypt(token_blob).decode()
