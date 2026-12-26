import time
import uuid
import jwt
from django.conf import settings

ALGORITHM = "HS256"
TOKEN_TYPE = "access"


class TokenError(Exception):
    """Raised for any token that must not be trusted. The message is safe to show the client."""


def create_access_token(user_id, minutes=None):
    if minutes is None:
        minutes = settings.JWT_ACCESS_MINUTES
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + minutes * 60,
        "jti": uuid.uuid4().hex,  # unique id of this token
        "type": TOKEN_TYPE,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_access_token(token):
    """Verify signature, expiry, and type. Return the payload or raise TokenError."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.ExpiredSignatureError:
        raise TokenError("Token has expired")
    except jwt.InvalidTokenError:
        raise TokenError("Invalid token")

    if payload.get("type") != TOKEN_TYPE:
        raise TokenError("Wrong token type")

    return payload
