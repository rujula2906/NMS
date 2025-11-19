import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

# Add project root to path to allow imports
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from auth_server.app.main import app, get_db
from auth_server.app.database import Base
from auth_server.app import schemas, crud

# Setup the test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_auth.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_teardown():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    # Create a test user and client
    user_in = schemas.UserCreate(email="test@example.com", password="testpassword")
    crud.create_user(db, user_in)
    client_in = schemas.ClientCreate(client_id="testclient", client_secret="testsecret", client_name="Test Client")
    crud.create_client(db, client_in)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

def test_password_grant_token():
    response = client.post("/token", data={
        "grant_type": "password",
        "username": "test@example.com",
        "password": "testpassword"
    })
    assert response.status_code == 200
    json = response.json()
    assert "access_token" in json
    assert json["token_type"] == "bearer"

def test_client_credentials_grant_token():
    response = client.post("/token", data={
        "grant_type": "client_credentials",
        "client_id": "testclient",
        "client_secret": "testsecret"
    })
    assert response.status_code == 200
    json = response.json()
    assert "access_token" in json
    assert json["token_type"] == "bearer"

def test_introspection():
    # Get a token first
    response = client.post("/token", data={"grant_type": "client_credentials", "client_id": "testclient", "client_secret": "testsecret"})
    token = response.json()["access_token"]

    # Introspect it
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/introspect", headers=headers)
    assert response.status_code == 200
    json = response.json()
    assert json["active"] is True
    assert json["client_id"] == "testclient"

def test_revocation():
    # Get a token
    response = client.post("/token", data={"grant_type": "client_credentials", "client_id": "testclient", "client_secret": "testsecret"})
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Revoke it
    response = client.post("/revoke", headers=headers)
    assert response.status_code == 200
    assert response.json() == {"message": "Token successfully revoked"}

    # Check if it's really revoked via introspection
    response = client.post("/introspect", headers=headers)
    assert response.status_code == 200
    assert response.json()["active"] is False
