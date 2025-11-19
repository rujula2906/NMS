import streamlit as st
import requests
import pandas as pd
import jwt
import time

st.set_page_config(page_title="NMS API Gateway Dashboard", layout="wide")

# Configuration
GATEWAY_URL = "http://localhost:80" # Kong's HTTP port
AUTH_SERVER_TOKEN_URL = f"{GATEWAY_URL}/auth/token"
NMS_API_BASE_URL = f"{GATEWAY_URL}/nms"

st.title("NMS API Gateway Dashboard")

# --- Authentication Section ---
st.header("1. Get API Access Token")

auth_method = st.radio("Authentication Method", ("Client Credentials", "Password Grant (for users)"))

if 'access_token' not in st.session_state:
    st.session_state.access_token = ""

if auth_method == "Client Credentials":
    client_id = st.text_input("Client ID", "testclient")
    client_secret = st.text_input("Client Secret", "testsecret", type="password")
    if st.button("Get Token (Client Credentials)"):
        payload = {
            'grant_type': 'client_credentials',
            'client_id': client_id,
            'client_secret': client_secret
        }
        try:
            response = requests.post(AUTH_SERVER_TOKEN_URL, data=payload)
            if response.status_code == 200:
                st.session_state.access_token = response.json()["access_token"]
                st.success("Token acquired successfully!")
            else:
                st.error(f"Failed to get token: {response.text}")
        except requests.exceptions.ConnectionError as e:
            st.error(f"Connection Error: Could not connect to the API Gateway at {GATEWAY_URL}. Is it running?")

elif auth_method == "Password Grant (for users)":
    username = st.text_input("Username (email)", "admin@example.com")
    password = st.text_input("Password", "adminpass", type="password")
    if st.button("Get Token (Password Grant)"):
        payload = {
            'grant_type': 'password',
            'username': username,
            'password': password
        }
        try:
            response = requests.post(AUTH_SERVER_TOKEN_URL, data=payload)
            if response.status_code == 200:
                st.session_state.access_token = response.json()["access_token"]
                st.success("Token acquired successfully!")
            else:
                st.error(f"Failed to get token: {response.text}")
        except requests.exceptions.ConnectionError as e:
            st.error(f"Connection Error: Could not connect to the API Gateway at {GATEWAY_URL}. Is it running?")


if st.session_state.access_token:
    st.text_area("Current Access Token", st.session_state.access_token, height=150)
    try:
        decoded_token = jwt.decode(st.session_state.access_token, options={"verify_signature": False})
        st.json(decoded_token)
    except jwt.exceptions.DecodeError:
        st.warning("Could not decode JWT token.")

# --- API Interaction Section ---
st.header("2. Interact with NMS API via Gateway")

if not st.session_state.access_token:
    st.warning("You need an access token to interact with the NMS API.")
else:
    headers = {"Authorization": f"Bearer {st.session_state.access_token}"}
    
    api_endpoint = st.selectbox("Select NMS Endpoint", ["/devices", "/alarms", "/metrics"])
    
    if st.button(f"Call GET {api_endpoint}"):
        try:
            with st.spinner(f"Calling {NMS_API_BASE_URL}{api_endpoint}..."):
                start_time = time.time()
                response = requests.get(f"{NMS_API_BASE_URL}{api_endpoint}", headers=headers)
                end_time = time.time()
                
                st.subheader("Response")
                st.write(f"Status Code: `{response.status_code}`")
                st.write(f"Response Time: `{end_time - start_time:.2f}s`")

                if response.status_code == 200:
                    try:
                        df = pd.DataFrame(response.json())
                        st.dataframe(df)
                    except:
                        st.json(response.json())
                else:
                    st.error("API call failed.")
                    st.json(response.json())

        except requests.exceptions.ConnectionError as e:
            st.error(f"Connection Error: Could not connect to the API Gateway at {GATEWAY_URL}.")

# --- Health Check Section ---
st.header("3. Service Health Status")
if st.button("Check Health"):
    services = {
        "API Gateway (NMS Route)": f"{NMS_API_BASE_URL}/health",
        "Auth Server": f"{GATEWAY_URL}/auth/health",
    }
    health_status = {}
    for service, url in services.items():
        try:
            # For NMS route, we need auth
            auth_header = headers if "NMS" in service and st.session_state.access_token else {}
            response = requests.get(url, headers=auth_header, timeout=5)
            if response.status_code == 200:
                health_status[service] = "✅ Healthy"
            else:
                health_status[service] = f"❌ Unhealthy (Code: {response.status_code})"
        except requests.exceptions.RequestException:
            health_status[service] = "❌ Unreachable"
    
    st.table(pd.DataFrame.from_dict(health_status, orient='index', columns=['Status']))
