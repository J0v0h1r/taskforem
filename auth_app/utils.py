import jwt
import bcrypt
from datetime import datetime, timedelta
from django.conf import settings


def hash_password(password: str) -> str:
    """Kheshiruem parol s pomoshchyu bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def check_password(password: str, hashed: str) -> bool:
    """Proveryaem parol"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def generate_token(user_id: int) -> str:
    """Sozdaem JWT token dlya polzovatelya"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow(),
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def decode_token(token: str) -> dict | None:
    """Rasshifrovyvaem token i poluchaem user_id
    Vozvraschaem None esli token nevaliден ili prosrochен"""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # token ustarel
    except jwt.InvalidTokenError:
        return None  # token nevaliден
