"""Cifratura del refresh token YouTube con una chiave derivata dal client secret."""
import base64
import hashlib

from cryptography.fernet import Fernet


def _fernet(secret: str) -> Fernet:
    key = base64.urlsafe_b64encode(hashlib.sha256(("clipping:" + secret).encode()).digest())
    return Fernet(key)


def encrypt(value: str, secret: str) -> str:
    return _fernet(secret).encrypt(value.encode()).decode()


def decrypt(value: str, secret: str) -> str:
    return _fernet(secret).decrypt(value.strip().encode()).decode()
