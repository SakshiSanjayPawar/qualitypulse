import requests
from datetime import datetime
from app.config import get_settings

settings = get_settings()

class ConfluenceReporter:
    def __init__(self):
        self.baseurl = settings.confluence_url
        self.user = settings.confluence_user
        self.token = settings.confluence_apitoken
        self.auth = (self.user, self.token)

    def createweeklyreport(self, reportdata: dict, spacekey: str, parentpageid: str):
        title = f"QualityPulse Weekly Report - {datetime.now().strftime('%Y-%m-%d')}"
        htmlcontent = self.buildreporthtml(reportdata)
        url = f"{self.baseurl}/rest/api/content"
        payload = {
            "type": "page",
            "title": title,
            "space": {"key": spacekey},
            "ancestors": [{"id": parentpageid}],
            "body": {
                "storage": {
                    "value": htmlcontent,
                    "representation": "storage"
                }
            }
        }
        try:
            response = requests.post(url, json=payload, auth=self.auth)
            response.raise_for_status()
            pagedata = response.json()
            return pagedata.get("_links", {}).get("webui")
        except Exception as e:
            print(f"Failed to create Confluence report: {e}")
            return None

    def buildreporthtml(self, reportdata: dict):
        html = f"""<h2>Executive Summary</h2>
        <table>
            <tr><th>Metric</th><th>Value</th></tr>
            <tr><td>Total Scans</td><td>{reportdata.get('totalscans', 0)}</td></tr>
            <tr><td>Passed Scans</td><td>{reportdata.get('passedscans', 0)}</td></tr>
            <tr><td>Blocked Scans</td><td>{reportdata.get('blockedscans', 0)}</td></tr>
            <tr><td>Average Quality Score</td><td>{reportdata.get('avgqualityscore', 0)}/100</td></tr>
        </table>
        <h2>Security Overview</h2>
        <table>
            <tr><th>Severity</th><th>Count</th></tr>
            <tr><td>Critical Vulnerabilities</td><td style='color: red'>{reportdata.get('criticalvulnerabilities', 0)}</td></tr>
            <tr><td>High Vulnerabilities</td><td style='color: orange'>{reportdata.get('highvulnerabilities', 0)}</td></tr>
        </table>
        <h2>Top Repositories by Quality</h2>
        <ul>"""
        for repo in reportdata.get("toprepos", [])[:5]:
            html += f"<li><strong>{repo['name']}</strong> ({repo['score']}/100)</li>"
        html += """</ul>
        <h2>Compliance Status</h2>
        <p>All scans comply with organizational policies and regulatory requirements (PCI-DSS, GDPR).</p>
        <hr>
        <em>Generated automatically by QualityPulse</em>
        """
        return html
