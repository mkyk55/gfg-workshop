from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import User

passwords = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)


def create_token(user_id: int) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {'sub': str(user_id), 'iat': now, 'exp': now + timedelta(minutes=settings.access_token_minutes)},
        settings.jwt_secret,
        algorithm='HS256',
    )


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expired credentials', headers={'WWW-Authenticate': 'Bearer'})
    if credentials is None or credentials.scheme.lower() != 'bearer':
        raise error
    try:
        payload = jwt.decode(credentials.credentials, get_settings().jwt_secret, algorithms=['HS256'], options={'require': ['exp', 'iat', 'sub']})
        user_id = int(payload['sub'])
    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise error
    user = db.get(User, user_id)
    if user is None:
        raise error
    return user
