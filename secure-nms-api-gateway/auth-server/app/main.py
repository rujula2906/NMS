from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import Optional
import os

from . import crud, models, schemas, security
from .database import SessionLocal, engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OAuth2 and JWT Authentication Server",
    description="Provides OAuth2 client_credentials and password flows with JWT.",
    version="0.1.0",
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    # Create a default admin user if not exists
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    if not crud.get_user_by_email(db, email=admin_email):
        admin_password = os.getenv("ADMIN_PASSWORD", "adminpass")
        user_in = schemas.UserCreate(email=admin_email, password=admin_password)
        crud.create_user(db, user_in)
        print(f"Default admin user '{admin_email}' created.")

    # Create a default client if not exists
    client_id = os.getenv("CLIENT_ID", "testclient")
    if not crud.get_client_by_client_id(db, client_id=client_id):
        client_secret = os.getenv("CLIENT_SECRET", "testsecret")
        client_in = schemas.ClientCreate(client_id=client_id, client_secret=client_secret, client_name="Test Client")
        crud.create_client(db, client_in)
        print(f"Default client '{client_id}' created.")
    db.close()


@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    grant_type: str = Form(...),
    username: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    scope: str = Form(""),
    client_id: Optional[str] = Form(None),
    client_secret: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    scopes = scope.split() if scope else []

    if grant_type == "password":
        if not username or not password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username and password are required for password grant type",
            )
        user = crud.get_user_by_email(db, email=username)
        if not user or not security.verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token_data = {"sub": user.email, "scopes": scopes}

    elif grant_type == "client_credentials":
        if not client_id or not client_secret:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Client ID and secret are required for client_credentials grant type",
            )
        client = crud.get_client_by_client_id(db, client_id=client_id)
        if not client or not security.verify_password(client_secret, client.client_secret_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid client credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token_data = {"client_id": client.client_id, "scopes": scopes}
    
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported grant type")

    access_token, jti, expires_at = security.create_access_token(data=token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": security.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }

@app.post("/introspect", response_model=schemas.TokenIntrospection)
async def introspect_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = security.decode_access_token(token)
    if payload is None:
        return {"active": False}

    jti = payload.get("jti")
    if jti and crud.is_token_revoked(db, jti):
        return {"active": False}

    return {
        "active": True,
        "scope": " ".join(payload.get("scopes", [])),
        "client_id": payload.get("client_id"),
        "sub": payload.get("sub"),
        "exp": payload.get("exp"),
        "iat": payload.get("iat"),
        "nbf": payload.get("nbf"),
        "token_type": "bearer",
        "jti": jti,
    }

@app.post("/revoke")
async def revoke_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = security.decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")
    
    jti = payload.get("jti")
    if not jti:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token does not have a JTI")

    if crud.is_token_revoked(db, jti):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token already revoked")

    crud.revoke_token(db, jti)
    return {"message": "Token successfully revoked"}

@app.get("/.well-known/jwks.json")
def jwks():
    # This endpoint is for services that need to fetch the public key to verify JWTs.
    # Kong's JWT plugin can use this.
    from jose import jwk
    from jose.backends.cryptography_backend import CryptographyBackend
    
    key = CryptographyBackend()._jwk_from_pem(security.PUBLIC_KEY, jwk.ALGORITHMS.RS256)
    return {"keys": [key]}

@app.get("/health")
def health_check():
    return {"status": "ok"}
