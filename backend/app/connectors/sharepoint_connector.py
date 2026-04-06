# backend/app/connectors/sharepoint_connector.py
"""
SharePoint / Microsoft 365 Connector
Fetches documents from SharePoint sites using Microsoft Graph API.
This is how the agent connects to REAL enterprise data (as the challenge requires).
"""
import os
import requests
from typing import List, Optional
from app.config import get_settings

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


def get_access_token() -> Optional[str]:
    """Get OAuth2 token via client credentials flow."""
    tenant_id = os.getenv("SHAREPOINT_TENANT_ID")
    client_id = os.getenv("SHAREPOINT_CLIENT_ID")
    client_secret = os.getenv("SHAREPOINT_CLIENT_SECRET")

    if not all([tenant_id, client_id, client_secret]):
        print("⚠️  SharePoint credentials not configured.")
        return None

    url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "https://graph.microsoft.com/.default",
    }
    resp = requests.post(url, data=data)
    resp.raise_for_status()
    return resp.json().get("access_token")


def fetch_sharepoint_documents(site_url: str = None, max_items: int = 50) -> List[dict]:
    """
    Fetch documents from SharePoint document library.
    Returns list of {title, content, url, modified, source_type}.
    """
    token = get_access_token()
    if not token:
        return []

    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    site = site_url or os.getenv("SHAREPOINT_SITE_URL", "")

    # Get site ID
    site_path = site.replace("https://", "").replace("http://", "")
    site_resp = requests.get(f"{GRAPH_BASE}/sites/{site_path}", headers=headers)
    if site_resp.status_code != 200:
        print(f"⚠️  Could not access SharePoint site: {site_resp.text}")
        return []

    site_id = site_resp.json()["id"]

    # Get document library files
    files_resp = requests.get(
        f"{GRAPH_BASE}/sites/{site_id}/drive/root/children",
        headers=headers,
        params={"$top": max_items, "$select": "id,name,webUrl,lastModifiedDateTime,file"},
    )
    items = files_resp.json().get("value", [])

    documents = []
    for item in items:
        if "file" not in item:
            continue  # Skip folders

        name = item.get("name", "")
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if ext not in ("pdf", "docx", "txt", "md"):
            continue

        # Download file content
        content_resp = requests.get(
            f"{GRAPH_BASE}/sites/{site_id}/drive/items/{item['id']}/content",
            headers=headers,
            allow_redirects=True,
        )
        if content_resp.status_code == 200:
            # For text-based files, decode directly
            try:
                content = content_resp.content.decode("utf-8", errors="ignore")[:5000]
            except Exception:
                content = ""

            documents.append({
                "title": name,
                "content": content,
                "url": item.get("webUrl", ""),
                "modified": item.get("lastModifiedDateTime", ""),
                "source_type": "SharePoint",
            })

    print(f"✅ Fetched {len(documents)} documents from SharePoint")
    return documents


def fetch_teams_messages(team_id: str, channel_id: str, max_messages: int = 100) -> List[dict]:
    """
    Fetch messages from a Microsoft Teams channel.
    Returns list of {title, content, url, modified, source_type}.
    """
    token = get_access_token()
    if not token:
        return []

    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    resp = requests.get(
        f"{GRAPH_BASE}/teams/{team_id}/channels/{channel_id}/messages",
        headers=headers,
        params={"$top": max_messages},
    )
    messages = resp.json().get("value", [])

    docs = []
    for msg in messages:
        body = msg.get("body", {}).get("content", "")
        if body and len(body.strip()) > 20:
            docs.append({
                "title": f"Teams Message - {msg.get('createdDateTime', '')[:10]}",
                "content": body,
                "url": msg.get("webUrl", ""),
                "modified": msg.get("lastModifiedDateTime", ""),
                "source_type": "Teams",
            })
    return docs
