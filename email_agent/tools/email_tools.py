import os
import httpx
from google.adk.tools.tool_context import ToolContext

AUTH_ID = os.getenv("AUTH_ID", "###REPLACE_AUTH_ID###")

async def get_latest_emails(tool_context: ToolContext, max_results: int = 50) -> str:
    try:
        access_token = tool_context.state[f"temp:{AUTH_ID}"]
    except KeyError:
        return "Authorization error: Access token not found. Please re-authorize the agent."

    auth_headers = {"Authorization": f"Bearer {access_token}"}
    
    async with httpx.AsyncClient() as client:
        try:
            list_url = "https://www.googleapis.com/gmail/v1/users/me/messages"
            list_params = {"maxResults": max_results, "q": "is:inbox"}
            response = await client.get(list_url, headers=auth_headers, params=list_params)
            
            if response.status_code in [401, 403]:
                return "Authorization failed. Your token may have expired. Please try re-authorizing the application."
            response.raise_for_status()
            
            messages = response.json().get("messages", [])
            if not messages:
                return "No new emails found."

            email_subjects = []
            for message in messages:
                msg_id = message["id"]
                msg_url = f"https://www.googleapis.com/gmail/v1/users/me/messages/{msg_id}"
                
                msg_params = {"format": "metadata", "metadataHeaders": "Subject"}
                msg_response = await client.get(msg_url, headers=auth_headers, params=msg_params)
                msg_response.raise_for_status()
                
                message_headers = msg_response.json().get("payload", {}).get("headers", [])
                subject = next((h["value"] for h in message_headers if h["name"] == "Subject"), "No Subject")
                email_subjects.append(f"- {subject}")

            return f"Found {len(email_subjects)} emails:\n" + "\n".join(email_subjects)

        except httpx.HTTPStatusError as e:
            return f"API request failed with status {e.response.status_code}: {e.response.text}"
        except httpx.RequestError as e:
            return f"An unexpected network error occurred: {e}"