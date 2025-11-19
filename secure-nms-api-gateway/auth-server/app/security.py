import os

# Use PBKDF2 for password hashing to avoid native bcrypt backend constraints in tests.
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import uuid

# Password Hashing
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "insecure-dev-secret")
ALGORITHM = os.getenv("ALGORITHM", "RS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# Load RSA keys
def _use_symmetric_fallback(reason: str):
    global PRIVATE_KEY, PUBLIC_KEY, ALGORITHM
    print(f"WARNING: {reason} Using SECRET_KEY for HS256. This is not secure for production.")
    PRIVATE_KEY = SECRET_KEY
    PUBLIC_KEY = SECRET_KEY
    if ALGORITHM == "RS256":
        ALGORITHM = "HS256"


def _looks_like_pem(data: bytes) -> bool:
    return data.strip().startswith(b"-----BEGIN")


try:
    with open("dev-certs/jwt-private.pem", "rb") as f:
        PRIVATE_KEY = f.read()
    with open("dev-certs/jwt-public.pem", "rb") as f:
        PUBLIC_KEY = f.read()
    if not (_looks_like_pem(PRIVATE_KEY) and _looks_like_pem(PUBLIC_KEY)):
        raise ValueError("Invalid PEM format")
except (FileNotFoundError, ValueError):
    # This is a fallback for environments where files are missing or only contain placeholders.
    _use_symmetric_fallback("JWT RSA keys are missing or invalid.")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "jti": str(uuid.uuid4()) # Unique token identifier
    })
    
    encoded_jwt = jwt.encode(to_encode, PRIVATE_KEY, algorithm=ALGORITHM)
    return encoded_jwt, to_encode['jti'], expire.timestamp()

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, PUBLIC_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
