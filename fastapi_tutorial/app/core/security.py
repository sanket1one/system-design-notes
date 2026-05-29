"""
1. Password Hashing: Verifying and hashing passwords using passlib[bcrypt].
2. JWT Token Operations: Generating cryptographically signed JSON Web Tokens using PyJWT.

"""

# pyrefly: ignore [missing-import]
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from app.core.config import settings
import jwt

# 1. Initialize CrytoContext for password hasing using bcrypt

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 2. Hashing helper functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain text password against its hash stored in the DB."""
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password: str) -> str:
    """Generates a secure bcrypt hash of a plain text password."""
    return pwd_context.hash(password)

# 3. JWT Token Helper Function
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Generates a secure, signed JWT access token.
    - 'data': A dict containing custom claims, usually {"sub": user_email}.
    - 'expires_delta': Optional token lifetime (falls back to config default).
    """
    to_encode = data.copy()

    # Calculate expiry datetime
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # Standard JWT claim for expiration: 'exp'
    to_encode.update({"exp": expire})
    
    # Encode and sign the token using our secret key and algorithm
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


    