from pydantic import BaseModel, EmailStr
from typing import Optional

# User Schemas
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    id: int
    is_active: bool

    class Config:
        orm_mode = True

# Client Schemas
class ClientBase(BaseModel):
    client_id: str
    client_name: str

class ClientCreate(ClientBase):
    client_secret: str

class ClientInDB(ClientBase):
    id: int

    class Config:
        orm_mode = True

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: Optional[str] = None

class TokenData(BaseModel):
    sub: Optional[str] = None
    client_id: Optional[str] = None
    scopes: list[str] = []

class TokenIntrospection(BaseModel):
    active: bool
    scope: Optional[str] = None
    client_id: Optional[str] = None
    sub: Optional[str] = None
    exp: Optional[int] = None
    iat: Optional[int] = None
    nbf: Optional[int] = None
    token_type: Optional[str] = None
    jti: Optional[str] = None
