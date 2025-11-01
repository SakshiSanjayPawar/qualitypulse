import requests
from app.config import get_settings

settings = get_settings()

class GitHubIntegration:
    def __init__(self):
        self.token = settings.github_token
        self.baseurl = "https://api.github.com"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json"
        }

    def updateprstatus(self, repository: str, commitsha: str, status: str, score: float, detailsurl: str):
        statemap = {
            "pass": "success",
            "conditional": "pending",
            "blocked": "failure"
        }
        url = f"{self.baseurl}/repos/{repository}/statuses/{commitsha}"
        payload = {
            "state": statemap.get(status, "pending"),
            "target_url": detailsurl,
            "description": f"Quality Score {score}/100 - {status.upper()}",
            "context": "QualityPulse/code-quality"
        }
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to update GitHub status: {e}")
            return None

    def postprcomment(self, repository: str, prnumber: int, findings: dict, score: float, status: str):
        url = f"{self.baseurl}/repos/{repository}/issues/{prnumber}/comments"
        comment = self.buildcommentmarkdown(findings, score, status)
        payload = {"body": comment}
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Failed to post PR comment: {e}")
            return None

    def buildcommentmarkdown(self, findings: dict, score: float, status: str):
        statusemoji = {
            "pass": "✅",
            "conditional": "⚠️",
            "blocked": "⛔"
        }
        security = findings.get("security", {})
        quality = findings.get("quality", {})
        coverage = findings.get("coverage", {})

        comment = f"{statusemoji.get(status)} **QualityPulse Analysis Report**\n"
        comment += f"**Overall Quality Score**: {score}/100 - **{status.upper()}**\n\n"
        comment += f"### Security Findings\n"
        comment += f"- Critical Issues: {security.get('critical', 0)}\n"
        comment += f"- High: {security.get('high', 0)}\n"
        comment += f"- Medium: {security.get('medium', 0)}\n"
        comment += f"- Low: {security.get('low', 0)}\n\n"
        comment += f"### Code Quality\n"
        comment += f"- Complexity: {quality.get('complexity', 'NA')}\n"
        comment += f"- Duplication: {quality.get('duplication', 0)}%\n"
        comment += f"- Code Smells: {quality.get('codesmells', 0)}\n\n"
        comment += f"### Test Coverage\n"
        comment += f"- Line Coverage: {coverage.get('line_coverage', 0)}%\n"
        comment += f"- Branch Coverage: {coverage.get('branch_coverage', 0)}%\n"
        comment += f"- Tests Status: {'Passed' if coverage.get('tests_passed', False) else 'Failed'}\n"
        if security.get("critical", 0) > 0 or security.get("high", 0) > 0:
            comment += "\n**Action Required**:\n"
            security_findings = security.get("findings", [])[:5]  # Top 5 findings
            for finding in security_findings:
                if finding.get("issue_severity") == "HIGH":
                    comment += f"- {finding.get('issue_text')} ({finding.get('filename')}:{finding.get('line_number')})\n"
        if status == "pass":
            comment += "\nAll quality gates passed! This PR is approved for merge.\n"
        elif status == "conditional":
            comment += "\nConditional approval required. Please review findings and obtain manual approval.\n"
        else:
            comment += "\nMerge blocked. Please fix critical issues before merging.\n"
        comment += "\n---\n_Powered by QualityPulse - Automated Code Quality Enforcement_"
        return comment
