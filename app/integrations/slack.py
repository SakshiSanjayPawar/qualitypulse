import requests
from app.config import get_settings

settings = get_settings()

class SlackNotifier:
    def __init__(self):
        self.webhookurl = settings.slack_webhook_url

    def sendscannotification(self, repository: str, branch: str, author: str, score: float, status: str, scanurl: str):
        colormap = {
            "pass": "#36a64f",
            "conditional": "#ffcc00",
            "blocked": "#ff0000"
        }
        emojimap = {
            "pass": "✅",
            "conditional": "⚠️",
            "blocked": "⛔"
        }
        payload = {
            "attachments": [
                {
                    "color": colormap.get(status, "#808080"),
                    "title": f"{emojimap.get(status)} QualityPulse Scan Complete",
                    "title_link": scanurl,
                    "fields": [
                        {"title": "Repository", "value": repository, "short": True},
                        {"title": "Branch", "value": branch, "short": True},
                        {"title": "Author", "value": author, "short": True},
                        {"title": "Quality Score", "value": f"{score}/100", "short": True},
                        {"title": "Status", "value": status.upper(), "short": True},
                    ],
                    "footer": "QualityPulse",
                    "footer_icon": "https://platform.slack-edge.com/img/default_application_icon.png"
                }
            ]
        }
        try:
            response = requests.post(self.webhookurl, json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Failed to send Slack notification: {e}")
            return False

    def sendcriticalalert(self, repository: str, criticalcount: int, scanurl: str):
        payload = {
            "text": ":rotating_light: CRITICAL SECURITY ALERT!",
            "attachments": [
                {
                    "color": "#ff0000",
                    "title": f"{criticalcount} Critical Security Issues Detected",
                    "text": f"Repository: {repository} - Action required!",
                    "title_link": scanurl,
                    "footer": "QualityPulse Security Scanner"
                }
            ]
        }
        try:
            response = requests.post(self.webhookurl, json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Failed to send critical alert: {e}")
            return False
