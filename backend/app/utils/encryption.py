"""Symmetric encryption for sensitive fields (e.g. github_token)."""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

from app.config.settings import settings


def _resolve_key() -> bytes:
    raw = settings.encryption_key.strip()
    if not raw:
        # Fallback derived from JWT secret for local/dev environments. Production
        # MUST set ENCRYPTION_KEY to a Fernet-generated key.
        digest = hashlib.sha256(settings.jwt_secret.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest)
    if len(raw) == 44 and raw.endswith("="):
        return raw.encode("utf-8")
    digest = hashlib.sha256(raw.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


_fernet = Fernet(_resolve_key())


def encrypt_value(plaintext: str) -> str:
    if plaintext is None:
        return None  # type: ignore[return-value]
    return _fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_value(ciphertext: str) -> str:
    if ciphertext is None:
        return None  # type: ignore[return-value]
    try:
        return _fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt value: invalid token") from exc
