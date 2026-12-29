import hashlib
import hmac
import time


def sign(secret: str, purpose: str, user_id: int, ttl: int) -> str:
    body = f"{user_id}.{int(time.time()) + ttl}"
    return f"{body}.{_mac(secret, purpose, body)}"


def verify(secret: str, purpose: str, token: str) -> int | None:
    try:
        user_id, expires, mac = token.split(".")
        valid = hmac.compare_digest(
            mac, _mac(secret, purpose, f"{user_id}.{expires}")
        )
        return int(user_id) if valid and int(expires) > time.time() else None
    except (ValueError, TypeError):
        return None


def _mac(secret: str, purpose: str, body: str) -> str:
    message = f"{purpose}:{body}".encode()
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
