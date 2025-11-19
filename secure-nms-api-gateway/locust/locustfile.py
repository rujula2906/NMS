from locust import HttpUser, task, between

class ApiUser(HttpUser):
    wait_time = between(1, 3)
    access_token = None
    
    def on_start(self):
        """Called when a Locust start before any task is scheduled."""
        self.client.verify = False # Allow self-signed certs if using HTTPS
        self.get_token()

    def get_token(self):
        """Get access token using client credentials."""
        payload = {
            'grant_type': 'client_credentials',
            'client_id': 'testclient',
            'client_secret': 'testsecret'
        }
        response = self.client.post("/auth/token", data=payload)
        if response.status_code == 200:
            self.access_token = response.json()["access_token"]
        else:
            print("Failed to get token")

    @task
    def get_devices(self):
        if self.access_token:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            self.client.get("/nms/devices", headers=headers, name="/nms/devices")

    @task
    def get_alarms(self):
        if self.access_token:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            self.client.get("/nms/alarms", headers=headers, name="/nms/alarms")
