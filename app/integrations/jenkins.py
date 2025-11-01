import requests
from app.config import get_settings

settings = get_settings()

class JenkinsIntegration:
    def __init__(self):
        self.url = settings.jenkins_url
        self.user = settings.jenkins_user
        self.token = settings.jenkins_token
        self.auth = (self.user, self.token)

    def trigger_job(self, job_name: str, parameters: dict):
        api_url = f"{self.url}/job/{job_name}/buildWithParameters"
        try:
            response = requests.post(api_url, params=parameters, auth=self.auth)
            response.raise_for_status()
            return response.status_code == 201
        except Exception as e:
            print(f"Failed to trigger Jenkins job: {e}")
            return False

    def get_job_status(self, job_name: str):
        api_url = f"{self.url}/job/{job_name}/lastBuild/api/json"
        try:
            response = requests.get(api_url, auth=self.auth)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to fetch Jenkins job status: {e}")
            return None
