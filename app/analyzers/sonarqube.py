import subprocess
import requests
import time
from app.config import get_settings

settings = get_settings()

class SonarQubeAnalyzer:
    def __init__(self):
        self.sonar_url = settings.sonarqube_url
        self.sonar_token = settings.sonarqube_token

    def analyze(self, repo_path: str, scan_id: str):
        project_key = f"qualitypulse-{scan_id}"
        scanner_command = [
            "sonar-scanner",
            f"-Dsonar.projectKey={project_key}",
            f"-Dsonar.sources={repo_path}",
            f"-Dsonar.host.url={self.sonar_url}",
            f"-Dsonar.login={self.sonar_token}",
            "-Dsonar.python.version=3.11"
        ]
        try:
            result = subprocess.run(scanner_command, cwd=repo_path, capture_output=True, text=True, timeout=180)
            if result.returncode != 0:
                return {
                    "status": "error",
                    "message": result.stderr,
                    "findings": []
                }
            time.sleep(10)
            issues = self.fetch_issues(project_key)
            metrics = self.fetch_metrics(project_key)
            return {
                "status": "success",
                "issues": issues,
                "metrics": metrics,
                "complexity": metrics.get("complexity", 0),
                "duplication": metrics.get("duplicated_lines_density", 0),
                "codesmells": len([i for i in issues if i["type"] == "CODE_SMELL"])
            }
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "message": "SonarQube analysis timed out",
                "findings": []
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "findings": []
            }

    def fetch_issues(self, project_key: str):
        url = f"{self.sonar_url}/api/issues/search"
        params = {"componentKeys": project_key, "resolved": "false"}
        headers = {"Authorization": f"Bearer {self.sonar_token}"}
        response = requests.get(url, params=params, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return data.get("issues", [])
        return []

    def fetch_metrics(self, project_key: str):
        url = f"{self.sonar_url}/api/measures/component"
        params = {
            "component": project_key,
            "metricKeys": "complexity,duplicated_lines_density,coverage,code_smells,bugs,vulnerabilities"
        }
        headers = {"Authorization": f"Bearer {self.sonar_token}"}
        response = requests.get(url, params=params, headers=headers)
        if response.status_code == 200:
            data = response.json()
            measures = data.get("component", {}).get("measures", [])
            return {m["metric"]: float(m["value"]) for m in measures}
        return {}
