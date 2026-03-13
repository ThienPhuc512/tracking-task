import os, json, urllib.request
from django.conf import settings

def send_webhook(url: str, text: str):
    if not url:
        return
    # Try to be compatible with Slack & Discord:
    payload = {"text": text, "content": text}
    data = json.dumps(payload).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        # swallow errors in demo
        pass

def send_team_webhook(team, text: str):
    url = (getattr(team, "webhook_url", "") or getattr(settings, "GLOBAL_WEBHOOK_URL", ""))
    send_webhook(url, text)
