from sqlalchemy.orm import Session
from . import models, schemas, security

# User CRUD
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Client CRUD
def get_client_by_client_id(db: Session, client_id: str):
    return db.query(models.Client).filter(models.Client.client_id == client_id).first()

def create_client(db: Session, client: schemas.ClientCreate):
    hashed_secret = security.get_password_hash(client.client_secret)
    db_client = models.Client(
        client_id=client.client_id,
        client_secret_hash=hashed_secret,
        client_name=client.client_name
    )
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

# Token Revocation List CRUD
def revoke_token(db: Session, jti: str):
    db_revocation = models.TokenRevocation(jti=jti)
    db.add(db_revocation)
    db.commit()
    db.refresh(db_revocation)
    return db_revocation

def is_token_revoked(db: Session, jti: str):
    return db.query(models.TokenRevocation).filter(models.TokenRevocation.jti == jti).first() is not None
