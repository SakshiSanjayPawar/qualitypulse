import subprocess
import json
import os

class BanditScanner:
    def scan(self, repo_path: str, scan_id: str):
        output_file = f"tmp/bandit_{scan_id}.json"
        bandit_command = [
            "bandit", "-r", repo_path, "-f", "json", "-o", output_file
        ]
        try:
            subprocess.run(bandit_command, capture_output=True, text=True, timeout=120)
            if os.path.exists(output_file):
                with open(output_file, "r") as f:
                    results = json.load(f)
                findings = results.get("results", [])
                critical = [f for f in findings if f["issue_severity"] == "HIGH" and f["issue_confidence"] == "HIGH"]
                high = [f for f in findings if f["issue_severity"] == "HIGH"]
                medium = [f for f in findings if f["issue_severity"] == "MEDIUM"]
                low = [f for f in findings if f["issue_severity"] == "LOW"]
                os.remove(output_file)
                return {
                    "status": "success",
                    "total_issues": len(findings),
                    "critical": len(critical),
                    "high": len(high),
                    "medium": len(medium),
                    "low": len(low),
                    "findings": findings[:50]  # Limit to 50 for performance
                }
            else:
                return {
                    "status": "error",
                    "message": "Bandit output file not found",
                    "findings": []
                }
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "message": "Bandit scan timed out",
                "findings": []
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "findings": []
            }
