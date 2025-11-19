import pytest
import requests
import time

GATEWAY_URL = "http://localhost:80"
AUTH_SERVER_TOKEN_URL = f"{GATEWAY_URL}/auth/token"
NMS_API_BASE_URL = f"{GATEWAY_URL}/nms"

@pytest.fixture(scope="module")
def access_token():
    """Fixture to get an access token using client credentials."""
    # Wait for services to be ready
    for _ in range(10):
        try:
            requests.get(f"{GATEWAY_URL}/auth/health")
            break
        except requests.ConnectionError:
            time.sleep(5)
    else:
        pytest.fail("Could not connect to auth service.")

    payload = {
        'grant_type': 'client_credentials',
        'client_id': 'testclient',
        'client_secret': 'testsecret'
    }
    response = requests.post(AUTH_SERVER_TOKEN_URL, data=payload)
    if response.status_code != 200:
        pytest.fail(f"Could not get access token: {response.text}")
    
    return response.json()["access_token"]

def test_gateway_health_endpoints():
    """Test that the health endpoints of the services are reachable through the gateway."""
    response = requests.get(f"{GATEWAY_URL}/auth/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    
    # NMS health requires auth
    response = requests.get(f"{NMS_API_BASE_URL}/health")
    assert response.status_code == 401 # Unauthorized without token

def test_access_nms_api_with_valid_token(access_token):
    """Test that we can access a protected NMS endpoint with a valid token."""
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{NMS_API_BASE_URL}/devices", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_access_nms_api_with_invalid_token():
    """Test that we get a 401 Unauthorized when using a bad token."""
    headers = {"Authorization": "Bearer invalidtoken"}
    response = requests.get(f"{NMS_API_BASE_URL}/devices", headers=headers)
    assert response.status_code == 401

def test_rate_limiting():
    """A very basic test to see if rate limiting is active."""
    # This test is hard to write reliably without more control.
    # We just check that the headers are present.
    headers = {"Authorization": "Bearer sometoken"} # Doesn't need to be valid for this check
    response = requests.get(f"{NMS_API_BASE_URL}/devices", headers=headers)
    # Kong adds rate limiting headers to the response
    assert "X-RateLimit-Limit-Minute" in response.headers
    assert "X-RateLimit-Remaining-Minute" in response.headers
